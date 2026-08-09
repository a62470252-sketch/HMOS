from __future__ import annotations

import argparse
import hashlib
import json
import os
import secrets
import shutil
import threading
import webbrowser
from datetime import datetime
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from PIL import Image, ImageOps

import runtime_config


ROOT = Path(__file__).resolve().parent
STATE_NAME = "hero_selections.json"
STATE_VERSION = 1
GENERATOR_VERSION = "8.5-hero-approval-lock"


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _visual_signature(path: Path) -> str:
    with Image.open(path) as source:
        sample = ImageOps.fit(source.convert("RGB"), (16, 16), method=Image.Resampling.LANCZOS)
    quantized = bytes((value // 8) * 8 for value in sample.tobytes())
    return quantized.hex()


def _visual_distance(first: str | None, second: str | None) -> float:
    if not first or not second:
        return 255.0
    try:
        first_bytes, second_bytes = bytes.fromhex(first), bytes.fromhex(second)
    except ValueError:
        return 255.0
    if len(first_bytes) != len(second_bytes) or not first_bytes:
        return 255.0
    return sum(abs(a - b) for a, b in zip(first_bytes, second_bytes)) / len(first_bytes)


def _atomic_json(path: Path, payload: dict) -> None:
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temporary, path)


def _validated_runtime_root(root: str | Path | None = None) -> Path:
    return runtime_config.select_runtime_root(source_root=ROOT, explicit=root)[0]


def load_state(root: Path | None = None) -> dict:
    runtime_root = _validated_runtime_root(root)
    path = runtime_root / STATE_NAME
    if not path.is_file():
        return {"version": STATE_VERSION, "artworks": {}, "history": []}
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"version": STATE_VERSION, "artworks": {}, "history": []}
    state.setdefault("version", STATE_VERSION)
    state.setdefault("artworks", {})
    state.setdefault("history", [])
    return state


def _find_output_root(root: Path | None = None, requested: str | Path | None = None) -> Path:
    runtime_root = _validated_runtime_root(root)
    if requested:
        output = runtime_config.resolve_contained_child(
            runtime_root, requested, "approval output"
        )
        if not (output / "CATALOG_DIVERSITY_CENTER.json").is_file():
            raise FileNotFoundError(f"Не найден CATALOG_DIVERSITY_CENTER.json: {output}")
        return output
    candidates = []
    for name in ("project_output_release", "project_output_preview"):
        candidate = runtime_config.resolve_contained_child(
            runtime_root, name, "approval output"
        )
        if (candidate / "CATALOG_DIVERSITY_CENTER.json").is_file():
            candidates.append(candidate)
    if candidates:
        return max(
            candidates,
            key=lambda item: (item / "CATALOG_DIVERSITY_CENTER.json").stat().st_mtime,
        )
    raise FileNotFoundError("Сначала запустите генератор карточек: центр вариантов Hero ещё не создан.")


def _load_center(output_root: Path) -> dict:
    return json.loads((output_root / "CATALOG_DIVERSITY_CENTER.json").read_text(encoding="utf-8"))


def _artwork(center: dict, artwork_id: str) -> dict:
    for artwork in center.get("artworks", []):
        if str(artwork.get("artwork_id")) == str(artwork_id):
            return artwork
    raise ValueError(f"Картина {artwork_id} отсутствует в текущем наборе")


def _candidate(center: dict, artwork_id: str, candidate_code: str) -> dict:
    artwork = _artwork(center, artwork_id)
    for candidate in artwork.get("candidates", []):
        if str(candidate.get("code")) == str(candidate_code):
            return candidate
    raise ValueError(f"Вариант {candidate_code} недоступен для картины {artwork_id}")


def _safe_output_asset(output_root: Path, value: str | None) -> Path | None:
    if not value:
        return None
    path = Path(value).resolve()
    try:
        path.relative_to(output_root.resolve())
    except ValueError:
        return None
    return path if path.is_file() else None


def _candidate_source(output_root: Path, candidate: dict) -> Path | None:
    return _safe_output_asset(output_root, candidate.get("output_path")) or _safe_output_asset(
        output_root, candidate.get("source_path")
    )


def _candidate_hash(output_root: Path, candidate: dict) -> str | None:
    source = _candidate_source(output_root, candidate)
    return _sha256(source) if source else None


def set_selection(
    root: Path,
    output_root: Path,
    artwork_id: str,
    candidate_code: str,
    status: str,
    reason: str = "",
    generator_version: str = GENERATOR_VERSION,
) -> dict:
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    root = _validated_runtime_root(root)
    status = status.upper()
    if status not in {"SELECTED", "APPROVED"}:
        raise ValueError("Допустимы только статусы SELECTED и APPROVED")
    center = _load_center(output_root)
    candidate = _candidate(center, artwork_id, candidate_code)
    source_hash = _candidate_hash(output_root, candidate)
    if not source_hash:
        raise ValueError("Файл выбранного варианта недоступен")
    state = load_state(root)
    old = state["artworks"].get(str(artwork_id))
    timestamp = _now()
    selected_at = timestamp
    if old and old.get("candidate") == candidate_code:
        selected_at = old.get("selected_at") or timestamp
    decision = {
        "mode": "locked",
        "candidate": candidate_code,
        "status": status,
        "selected_at": selected_at,
        "approved_at": timestamp if status == "APPROVED" else None,
        "reason": str(reason or "").strip(),
        "source_sha256": source_hash,
        "source_visual_signature": _visual_signature(_candidate_source(output_root, candidate)),
        "generator_version": generator_version,
    }
    state["artworks"][str(artwork_id)] = decision
    state["history"].append(
        {
            "changed_at": timestamp,
            "artwork_id": str(artwork_id),
            "action": "APPROVE" if status == "APPROVED" else "SELECT",
            "previous": old,
            "current": decision,
            "reason": decision["reason"],
        }
    )
    _atomic_json(root / STATE_NAME, state)
    return decision


def set_automatic(root: Path, artwork_id: str, reason: str = "") -> dict:
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    root = _validated_runtime_root(root)
    state = load_state(root)
    old = state["artworks"].get(str(artwork_id))
    timestamp = _now()
    decision = {
        "mode": "automatic",
        "candidate": None,
        "status": "AUTOMATIC",
        "selected_at": timestamp,
        "approved_at": None,
        "reason": str(reason or "").strip(),
        "source_sha256": None,
        "source_visual_signature": None,
        "generator_version": GENERATOR_VERSION,
    }
    state["artworks"][str(artwork_id)] = decision
    state["history"].append(
        {
            "changed_at": timestamp,
            "artwork_id": str(artwork_id),
            "action": "RETURN_TO_AUTOMATIC",
            "previous": old,
            "current": decision,
            "reason": decision["reason"],
        }
    )
    _atomic_json(root / STATE_NAME, state)
    return decision


def _copy_candidate_set(output_root: Path, candidate: dict, destination: Path, artwork_id: str) -> list[str]:
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    copied: list[str] = []
    source = _candidate_source(output_root, candidate)
    if not source:
        return copied
    destination.mkdir(parents=True, exist_ok=True)
    desktop_output = destination / f"{artwork_id}_HERO.jpg"
    shutil.copy2(source, desktop_output)
    copied.append(str(desktop_output))
    for mobile_value in candidate.get("mobile_outputs", []):
        mobile_source = _safe_output_asset(output_root, mobile_value)
        if not mobile_source:
            continue
        width = mobile_source.parent.name
        mobile_output = destination / "mobile" / width / f"{artwork_id}_HERO.jpg"
        mobile_output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mobile_source, mobile_output)
        copied.append(str(mobile_output))
    return copied


def refresh_approval_outputs(
    root: Path | None = None,
    output_root: Path | None = None,
    generator_version: str = GENERATOR_VERSION,
) -> dict:
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    root = _validated_runtime_root(root)
    output_candidate = (
        _find_output_root(root)
        if output_root is None
        else output_root
    )
    output_root = runtime_config.require_contained_path(
        root, output_candidate, "approval output"
    )
    center = _load_center(output_root)
    state = load_state(root)
    variant_root = output_root / "HERO_VARIANTS"
    selected_root = variant_root / "SELECTED_PREVIEW"
    approved_root = variant_root / "APPROVED_HERO"
    for exact in (selected_root, approved_root):
        if exact.is_dir():
            shutil.rmtree(exact)
    results = []
    for artwork in center.get("artworks", []):
        artwork_id = str(artwork.get("artwork_id"))
        auto_code = artwork.get("recommended_candidate")
        decision = state.get("artworks", {}).get(artwork_id, {})
        locked = decision.get("mode") == "locked" and bool(decision.get("candidate"))
        effective_code = str(decision.get("candidate")) if locked else str(auto_code or "")
        result = {
            "artwork_id": artwork_id,
            "mode": "LOCKED" if locked else "AUTOMATIC",
            "automatic_candidate": auto_code,
            "effective_candidate": effective_code or None,
            "decision_status": decision.get("status", "AUTOMATIC"),
            "health": "PASS",
            "issues": [],
            "notes": [],
            "selected_outputs": [],
            "approved_outputs": [],
        }
        try:
            candidate = _candidate(center, artwork_id, effective_code)
        except ValueError:
            candidate = None
            result["health"] = "STALE" if locked else "WARN"
            result["issues"].append("candidate_missing")
        if candidate:
            current_hash = _candidate_hash(output_root, candidate)
            if candidate.get("quality", {}).get("status") != "PASS":
                result["issues"].append("qa_not_passed")
            if locked and decision.get("source_sha256") != current_hash:
                source = _candidate_source(output_root, candidate)
                distance = _visual_distance(
                    decision.get("source_visual_signature"),
                    _visual_signature(source) if source else None,
                )
                result["visual_change_distance"] = round(distance, 3)
                if distance <= 4.0:
                    result["notes"].append("source_reencoded_visual_match")
                else:
                    result["issues"].append("source_changed")
            if not current_hash:
                result["issues"].append("source_missing")
            stale_source = any(issue in result["issues"] for issue in ("source_changed", "source_missing"))
            if result["issues"]:
                result["health"] = "STALE" if locked and stale_source else "WARN"
            if current_hash and not stale_source:
                result["selected_outputs"] = _copy_candidate_set(
                    output_root, candidate, selected_root, artwork_id
                )
                release_safe = (
                    center.get("mode") == "release"
                    and decision.get("status") == "APPROVED"
                    and candidate.get("quality", {}).get("status") == "PASS"
                    and candidate.get("source_readiness") == "READY"
                    and candidate.get("export_status") == "READY_COPY"
                )
                if release_safe:
                    result["approved_outputs"] = _copy_candidate_set(
                        output_root, candidate, approved_root, artwork_id
                    )
                elif decision.get("status") == "APPROVED":
                    result["issues"].append("approved_output_blocked_until_safe_release")
        artwork["hero_approval"] = result
        results.append(result)
    summary = {
        "generator_version": generator_version,
        "generated_at": _now(),
        "mode": center.get("mode"),
        "status": "WARN" if any(item["health"] != "PASS" for item in results) else "PASS",
        "locked_count": sum(item["mode"] == "LOCKED" for item in results),
        "approved_count": sum(item["decision_status"] == "APPROVED" for item in results),
        "stale_count": sum(item["health"] == "STALE" for item in results),
        "publication_copy_count": sum(bool(item["approved_outputs"]) for item in results),
        "selected_preview_directory": str(selected_root),
        "approved_directory": str(approved_root),
        "artworks": results,
    }
    center["hero_approval"] = {key: value for key, value in summary.items() if key != "artworks"}
    _atomic_json(output_root / "CATALOG_DIVERSITY_CENTER.json", center)
    _atomic_json(output_root / "HERO_APPROVAL_STATUS.json", summary)
    return summary


def _editor_html(token: str) -> str:
    return f"""<!doctype html><html lang='ru'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>HOLSTORY · Утверждение Hero</title><style>
:root{{--paper:#f2eee7;--card:#fffdf9;--ink:#403a34;--muted:#7c7167;--gold:#ad7e39;--line:#ddd0bf;--ok:#36745b;--warn:#a35338}}*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:15px/1.45 Segoe UI,Arial,sans-serif}}main{{max-width:1320px;margin:auto;padding:28px}}h1,h2{{font-family:Georgia,serif;font-weight:500}}header{{display:flex;justify-content:space-between;align-items:end;gap:18px}}.summary{{color:var(--muted)}}section{{margin:24px 0 34px}}.art-head{{display:flex;justify-content:space-between;align-items:center;gap:12px}}.cards{{display:grid;grid-template-columns:repeat(3,1fr);gap:16px}}article{{background:var(--card);border:1px solid var(--line);border-radius:18px;padding:12px;box-shadow:0 7px 22px #6e573516}}article.auto{{border-color:#cfb079}}article.locked{{outline:3px solid var(--gold)}}article.stale{{outline-color:var(--warn)}}.desktop{{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:11px;background:#ddd}}.mobiles{{display:grid;grid-template-columns:repeat(3,1fr);gap:5px;margin-top:6px}}.mobiles img{{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:6px}}.badges{{display:flex;gap:6px;flex-wrap:wrap;margin:9px 0}}.badge{{padding:4px 8px;border-radius:99px;background:#eee5d7;font-size:11px}}.badge.ok{{background:#dcece4;color:#215941}}.badge.warn{{background:#f5dfd5;color:#7f3825}}button{{border:0;border-radius:10px;padding:10px 12px;cursor:pointer;background:#4a433d;color:white}}button.gold{{background:var(--gold)}}button.light{{background:#e8ded0;color:#4a433d}}.actions{{display:flex;gap:8px;flex-wrap:wrap}}input{{width:100%;border:1px solid var(--line);border-radius:9px;padding:9px;margin:8px 0;background:white}}#toast{{position:fixed;right:20px;bottom:20px;background:#403a34;color:white;padding:12px 16px;border-radius:10px;display:none}}@media(max-width:820px){{main{{padding:14px}}header{{display:block}}.cards{{grid-template-columns:1fr}}}}
</style></head><body><main><header><div><h1>Утверждение Hero</h1><div class='summary' id='summary'>Загрузка…</div></div><button class='light' onclick='reload()'>Обновить</button></header><div id='app'></div></main><div id='toast'></div><script>
const TOKEN={json.dumps(token)}; let MODEL=null;
function esc(v){{return String(v??'').replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]))}}
function asset(a,c,w){{return `/asset?artwork=${{encodeURIComponent(a)}}&candidate=${{encodeURIComponent(c)}}&width=${{encodeURIComponent(w)}}`}}
function toast(t){{const e=document.getElementById('toast');e.textContent=t;e.style.display='block';setTimeout(()=>e.style.display='none',2400)}}
async function api(path,body){{const r=await fetch(path,{{method:'POST',headers:{{'Content-Type':'application/json','X-Hero-Token':TOKEN}},body:JSON.stringify(body)}});const j=await r.json();if(!r.ok)throw Error(j.error||'Ошибка');return j}}
async function choose(a,c,status){{const reason=document.getElementById(`reason-${{a}}`).value;try{{await api('/api/select',{{artwork_id:a,candidate:c,status,reason}});toast(status==='APPROVED'?'Hero утверждён':'Hero выбран');await reload()}}catch(e){{toast(e.message)}}}}
async function automatic(a){{const reason=document.getElementById(`reason-${{a}}`).value;try{{await api('/api/automatic',{{artwork_id:a,reason}});toast('Возвращён автоматический подбор');await reload()}}catch(e){{toast(e.message)}}}}
function render(model){{MODEL=model;const center=model.center,state=model.state,status=model.approval;document.getElementById('summary').textContent=`${{center.mode==='release'?'RELEASE':'PREVIEW'}} · заблокировано: ${{status.locked_count}} · утверждено: ${{status.approved_count}} · устарело: ${{status.stale_count}}`;const results=Object.fromEntries(status.artworks.map(x=>[x.artwork_id,x]));document.getElementById('app').innerHTML=center.artworks.map(a=>{{const id=String(a.artwork_id),decision=state.artworks[id]||{{}},health=results[id]||{{}},auto=String(a.recommended_candidate||'');const cards=a.candidates.map(c=>{{const code=String(c.code),locked=decision.mode==='locked'&&decision.candidate===code,autoPick=auto===code,cls=locked?'locked '+(health.health==='STALE'?'stale':''):autoPick?'auto':'';return `<article class='${{cls}}'><img class='desktop' src='${{asset(id,code,'desktop')}}'><div class='mobiles'>${{[320,375,430].map(w=>`<img src='${{asset(id,code,w)}}'>`).join('')}}</div><h3>${{esc(code)}}</h3><div>${{esc(c.title)}}</div><div class='badges'>${{autoPick?"<span class='badge'>Рекомендован</span>":''}}${{locked?"<span class='badge ok'>Выбран</span>":''}}${{decision.status==='APPROVED'&&locked?"<span class='badge ok'>Утверждён</span>":''}}${{health.health==='STALE'&&locked?"<span class='badge warn'>Требует проверки</span>":''}}${{health.health==='WARN'&&locked?"<span class='badge warn'>Есть предупреждение QA</span>":''}}<span class='badge'>QA ${{Number(c.quality.score||0).toFixed(1)}}</span></div><div class='actions'><button onclick="choose('${{esc(id)}}','${{esc(code)}}','SELECTED')">Выбрать</button><button class='gold' onclick="choose('${{esc(id)}}','${{esc(code)}}','APPROVED')">Утвердить</button></div></article>`}}).join('');return `<section><div class='art-head'><h2>Картина ${{esc(id)}}</h2><button class='light' onclick="automatic('${{esc(id)}}')">Вернуть авторежим</button></div><input id='reason-${{esc(id)}}' placeholder='Комментарий к решению (необязательно)' value='${{esc(decision.reason||'')}}'><div class='cards'>${{cards}}</div></section>`}}).join('')}}
async function reload(){{try{{const r=await fetch('/api/state');render(await r.json())}}catch(e){{toast(e.message)}}}}reload();
</script></body></html>"""


class HeroApprovalHandler(BaseHTTPRequestHandler):
    root = ROOT
    output_root: Path
    token = ""

    def log_message(self, format: str, *args: object) -> None:
        return

    def _json(self, payload: dict, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _state_payload(self) -> dict:
        approval = refresh_approval_outputs(self.root, self.output_root)
        return {"center": _load_center(self.output_root), "state": load_state(self.root), "approval": approval}

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        if parsed.path == "/":
            body = _editor_html(self.token).encode("utf-8")
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if parsed.path == "/api/state":
            self._json(self._state_payload())
            return
        if parsed.path == "/asset":
            query = parse_qs(parsed.query)
            try:
                artwork_id = query.get("artwork", [""])[0]
                code = query.get("candidate", [""])[0]
                width = query.get("width", ["desktop"])[0]
                candidate = _candidate(_load_center(self.output_root), artwork_id, code)
                if width == "desktop":
                    path = _candidate_source(self.output_root, candidate)
                else:
                    path = next(
                        (
                            item
                            for item in (_safe_output_asset(self.output_root, value) for value in candidate.get("mobile_outputs", []))
                            if item and item.parent.name == f"{int(width)}px"
                        ),
                        None,
                    )
                if not path:
                    raise FileNotFoundError
                body = path.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "image/jpeg")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
                self.wfile.write(body)
            except (ValueError, FileNotFoundError):
                self.send_error(HTTPStatus.NOT_FOUND)
            return
        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        if self.headers.get("X-Hero-Token") != self.token:
            self._json({"error": "Неверный локальный токен"}, HTTPStatus.FORBIDDEN)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 16384:
                raise ValueError("Некорректный запрос")
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            if self.path == "/api/select":
                set_selection(
                    self.root,
                    self.output_root,
                    str(payload.get("artwork_id", "")),
                    str(payload.get("candidate", "")),
                    str(payload.get("status", "")),
                    str(payload.get("reason", "")),
                )
            elif self.path == "/api/automatic":
                artwork_id = str(payload.get("artwork_id", ""))
                _artwork(_load_center(self.output_root), artwork_id)
                set_automatic(self.root, artwork_id, str(payload.get("reason", "")))
            else:
                self._json({"error": "Неизвестная команда"}, HTTPStatus.NOT_FOUND)
                return
            self._json(self._state_payload())
        except (ValueError, OSError, json.JSONDecodeError) as error:
            self._json({"error": str(error)}, HTTPStatus.BAD_REQUEST)


def serve(root: Path, output_root: Path, port: int, open_browser: bool = True) -> None:
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    root = _validated_runtime_root(root)
    token = secrets.token_urlsafe(24)
    handler = type("ConfiguredHeroApprovalHandler", (HeroApprovalHandler,), {})
    handler.root = root
    handler.output_root = output_root
    handler.token = token
    server = None
    for candidate_port in range(port, port + 20):
        try:
            server = ThreadingHTTPServer(("127.0.0.1", candidate_port), handler)
            break
        except OSError:
            continue
    if server is None:
        raise OSError("Не удалось открыть локальный порт редактора")
    url = f"http://127.0.0.1:{server.server_port}/"
    print(f"Hero Approval Editor: {url}")
    print("Редактор доступен только на этом компьютере. Для остановки закройте окно или нажмите Ctrl+C.")
    if open_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="HOLSTORY local Hero approval editor")
    parser.add_argument(
        "--runtime-root",
        default="",
        help=(
            "Local runtime directory; CLI overrides "
            f"{runtime_config.RUNTIME_ROOT_ENV}, default is .runtime"
        ),
    )
    parser.add_argument(
        "--output",
        default="",
        help="Relative child directory below runtime root",
    )
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--select", nargs=2, metavar=("ARTWORK", "CANDIDATE"))
    parser.add_argument("--status", choices=("SELECTED", "APPROVED"), default="SELECTED")
    parser.add_argument("--reason", default="")
    parser.add_argument("--automatic", metavar="ARTWORK")
    parser.add_argument("--refresh", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    runtime_root, _ = runtime_config.select_runtime_root(
        source_root=ROOT,
        explicit=args.runtime_root or None,
    )
    output_root = _find_output_root(runtime_root, args.output or None)
    if args.select:
        set_selection(runtime_root, output_root, args.select[0], args.select[1], args.status, args.reason)
        print(json.dumps(refresh_approval_outputs(runtime_root, output_root), ensure_ascii=False, indent=2))
        return
    if args.automatic:
        _artwork(_load_center(output_root), args.automatic)
        set_automatic(runtime_root, args.automatic, args.reason)
        print(json.dumps(refresh_approval_outputs(runtime_root, output_root), ensure_ascii=False, indent=2))
        return
    if args.refresh:
        print(json.dumps(refresh_approval_outputs(runtime_root, output_root), ensure_ascii=False, indent=2))
        return
    serve(runtime_root, output_root, args.port, not args.no_browser)


if __name__ == "__main__":
    raise SystemExit(runtime_config.run_cli_safely(main))
