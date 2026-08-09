from __future__ import annotations

import argparse
import io
import json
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

import hero_approval_editor as hero_approval
import runtime_config


ROOT = Path(__file__).resolve().parent
STATE_NAME = "card_approvals.json"
SNAPSHOT_DIRECTORY = Path("approval_data") / "card_snapshots"
GENERATOR_VERSION = "9.2.5-extrapolated-gallery-wrap"
VALID_STATUSES = {"IN_REVIEW", "APPROVED", "FIX_REQUIRED"}
SLIDE_TITLES = {
    "01": "Hero",
    "02": "Атмосфера",
    "03": "В интерьере",
    "04": "Палитра",
    "05": "Детали",
    "06": "Размеры",
    "07": "Материалы",
    "08": "Комплектация",
    "09": "Подарок",
    "10": "Финальный слайд",
    "11": "Поддержка",
}


def _slide_title(slide_id: str, filename: str) -> str:
    if slide_id.startswith("06-"):
        size = slide_id.split("-", 1)[1].replace("p", ",").replace("x", "×")
        return f"Размер {size}"
    return SLIDE_TITLES.get(slide_id, Path(filename).stem.split("_", 1)[-1].replace("_", " "))


def _now() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _validated_runtime_root(root: str | Path | None = None) -> Path:
    return runtime_config.select_runtime_root(source_root=ROOT, explicit=root)[0]


def load_state(root: Path | None = None) -> dict:
    runtime_root = _validated_runtime_root(root)
    path = runtime_root / STATE_NAME
    if not path.is_file():
        return {"version": 1, "artworks": {}, "history": []}
    try:
        state = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {"version": 1, "artworks": {}, "history": []}
    state.setdefault("version", 1)
    state.setdefault("artworks", {})
    state.setdefault("history", [])
    return state


def _load_catalog(output_root: Path) -> dict:
    artworks = []
    for report_path in sorted(output_root.glob("*/RASTER_QA_REPORT.json")):
        artwork_id = report_path.parent.name
        report = json.loads(report_path.read_text(encoding="utf-8"))
        slides = []
        report_slides = {str(item.get("file", "")): item for item in report.get("slides", [])}
        for source_path in sorted(report_path.parent.glob("[0-9][0-9]*_*.jpg")):
            filename = source_path.name
            item = report_slides.get(filename, {})
            slide_id = filename.split("_", 1)[0]
            if slide_id == "00":
                continue
            mobile = list(item.get("mobile_readiness", {}).get("widths", []))
            mobile_pass = bool(mobile) and all(width.get("status") == "PASS" for width in mobile)
            automated_pass = (
                not item.get("warnings")
                and item.get("text_integrity", {}).get("status") == "PASS"
                and mobile_pass
                and item.get("composition", {}).get("status") in {"PASS", "NOT_APPLICABLE"}
            )
            mobile_paths = []
            widths = [int(width.get("width", 0)) for width in mobile] or [320, 375, 430]
            for width_value in widths:
                path = report_path.parent / "mobile" / f"{width_value}px" / filename
                if path.is_file():
                    mobile_paths.append({"width": width_value, "path": str(path)})
            slides.append(
                {
                    "slide_id": slide_id,
                    "filename": filename,
                    "title": _slide_title(slide_id, filename),
                    "source_path": str(source_path),
                    "mobile_paths": mobile_paths,
                    "qa_status": "PASS" if automated_pass else "WARN",
                    "warnings": list(item.get("warnings", [])),
                    "text_status": item.get("text_integrity", {}).get("status", "UNKNOWN"),
                    "mobile_status": "PASS" if mobile_pass else "WARN",
                    "readiness_status": item.get("release_readiness", {}).get("status", "BLOCKED"),
                }
            )
        artworks.append({"artwork_id": artwork_id, "slides": slides})
    if not artworks:
        raise FileNotFoundError("Не найдены отчёты карточек. Сначала запустите генератор.")
    return {"mode": "release" if output_root.name.endswith("release") else "preview", "artworks": artworks}


def _find_artwork(catalog: dict, artwork_id: str) -> dict:
    for artwork in catalog.get("artworks", []):
        if str(artwork.get("artwork_id")) == str(artwork_id):
            return artwork
    raise ValueError(f"Картина {artwork_id} отсутствует в текущем наборе")


def _find_slide(catalog: dict, artwork_id: str, slide_id: str) -> dict:
    artwork = _find_artwork(catalog, artwork_id)
    normalized = str(slide_id).zfill(2)
    for slide in artwork.get("slides", []):
        if str(slide.get("slide_id")) == normalized:
            return slide
    raise ValueError(f"Слайд {normalized} отсутствует у картины {artwork_id}")


def _safe_current_asset(output_root: Path, value: str | None) -> Path | None:
    if not value:
        return None
    path = Path(value).resolve()
    try:
        path.relative_to(output_root.resolve())
    except ValueError:
        return None
    return path if path.is_file() else None


def _snapshot_root(root: Path, artwork_id: str, slide_id: str) -> Path:
    return root / SNAPSHOT_DIRECTORY / str(artwork_id) / str(slide_id).zfill(2)


def _save_snapshot(root: Path, output_root: Path, artwork_id: str, slide: dict) -> dict:
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    destination = _snapshot_root(root, artwork_id, slide["slide_id"])
    destination.mkdir(parents=True, exist_ok=True)
    source = _safe_current_asset(output_root, slide.get("source_path"))
    if not source:
        raise ValueError("Исходный файл слайда недоступен")
    desktop = destination / "desktop.jpg"
    shutil.copy2(source, desktop)
    mobile_outputs = []
    mobile_signatures = []
    for mobile in slide.get("mobile_paths", []):
        mobile_source = _safe_current_asset(output_root, mobile.get("path"))
        if not mobile_source:
            continue
        mobile_output = destination / f"{int(mobile.get('width', 0))}px.jpg"
        shutil.copy2(mobile_source, mobile_output)
        mobile_outputs.append(str(mobile_output))
        mobile_signatures.append(
            {
                "width": int(mobile.get("width", 0)),
                "source_sha256": hero_approval._sha256(mobile_source),
                "source_visual_signature": hero_approval._visual_signature(mobile_source),
            }
        )
    return {
        "desktop": str(desktop),
        "mobile": mobile_outputs,
        "mobile_signatures": mobile_signatures,
        "source_sha256": hero_approval._sha256(source),
        "source_visual_signature": hero_approval._visual_signature(source),
    }


def set_decision(
    root: Path,
    output_root: Path,
    artwork_id: str,
    slide_id: str,
    status: str,
    reason: str = "",
    generator_version: str = GENERATOR_VERSION,
) -> dict:
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    root = _validated_runtime_root(root)
    status = str(status).upper()
    if status not in VALID_STATUSES:
        raise ValueError("Недопустимый статус слайда")
    catalog = _load_catalog(output_root)
    slide = _find_slide(catalog, artwork_id, slide_id)
    state = load_state(root)
    artwork_state = state["artworks"].setdefault(str(artwork_id), {"slides": {}})
    artwork_state.setdefault("slides", {})
    old = artwork_state["slides"].get(str(slide["slide_id"]))
    timestamp = _now()
    snapshot = _save_snapshot(root, output_root, artwork_id, slide) if status == "APPROVED" else None
    decision = {
        "status": status,
        "reason": str(reason or "").strip(),
        "changed_at": timestamp,
        "approved_at": timestamp if status == "APPROVED" else None,
        "generator_version": generator_version,
        "snapshot": snapshot,
    }
    artwork_state["slides"][str(slide["slide_id"])] = decision
    state["history"].append(
        {
            "changed_at": timestamp,
            "artwork_id": str(artwork_id),
            "slide_id": str(slide["slide_id"]),
            "action": status,
            "previous": old,
            "current": decision,
            "reason": decision["reason"],
        }
    )
    hero_approval._atomic_json(root / STATE_NAME, state)
    return decision


def clear_decision(root: Path, artwork_id: str, slide_id: str, reason: str = "") -> None:
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    root = _validated_runtime_root(root)
    state = load_state(root)
    artwork_state = state.get("artworks", {}).setdefault(str(artwork_id), {"slides": {}})
    old = artwork_state.setdefault("slides", {}).pop(str(slide_id).zfill(2), None)
    state["history"].append(
        {
            "changed_at": _now(),
            "artwork_id": str(artwork_id),
            "slide_id": str(slide_id).zfill(2),
            "action": "CLEAR",
            "previous": old,
            "current": None,
            "reason": str(reason or "").strip(),
        }
    )
    hero_approval._atomic_json(root / STATE_NAME, state)


def _copy_slide_set(output_root: Path, slide: dict, destination: Path, artwork_id: str) -> list[str]:
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    source = _safe_current_asset(output_root, slide.get("source_path"))
    if not source:
        return []
    artwork_destination = destination / artwork_id
    artwork_destination.mkdir(parents=True, exist_ok=True)
    desktop_output = artwork_destination / slide["filename"]
    shutil.copy2(source, desktop_output)
    outputs = [str(desktop_output)]
    for mobile in slide.get("mobile_paths", []):
        mobile_source = _safe_current_asset(output_root, mobile.get("path"))
        if not mobile_source:
            continue
        mobile_output = artwork_destination / "mobile" / f"{int(mobile['width'])}px" / slide["filename"]
        mobile_output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(mobile_source, mobile_output)
        outputs.append(str(mobile_output))
    return outputs


def refresh_card_approval_outputs(
    root: Path | None = None,
    output_root: Path | None = None,
    generator_version: str = GENERATOR_VERSION,
) -> dict:
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    root = _validated_runtime_root(root)
    output_candidate = (
        hero_approval._find_output_root(root)
        if output_root is None
        else output_root
    )
    output_root = runtime_config.require_contained_path(
        root, output_candidate, "approval output"
    )
    catalog = _load_catalog(output_root)
    state = load_state(root)
    selected_root = output_root / "CARD_SELECTED_PREVIEW"
    approved_root = output_root / "APPROVED_CARD"
    for exact in (selected_root, approved_root):
        if exact.is_dir():
            shutil.rmtree(exact)
    results = []
    publication_cards = 0
    for artwork in catalog["artworks"]:
        artwork_id = str(artwork["artwork_id"])
        decisions = state.get("artworks", {}).get(artwork_id, {}).get("slides", {})
        slide_results = []
        for slide in artwork["slides"]:
            slide_id = str(slide["slide_id"])
            decision = decisions.get(slide_id, {})
            status = decision.get("status", "UNREVIEWED")
            issues = []
            notes = []
            current = _safe_current_asset(output_root, slide.get("source_path"))
            stale = False
            if status == "APPROVED":
                snapshot = decision.get("snapshot") or {}
                if not current or not snapshot.get("source_visual_signature"):
                    stale = True
                    issues.append("approved_source_missing")
                elif snapshot.get("source_sha256") != hero_approval._sha256(current):
                    distance = hero_approval._visual_distance(
                        snapshot.get("source_visual_signature"), hero_approval._visual_signature(current)
                    )
                    if distance <= 4.0:
                        notes.append("source_reencoded_visual_match")
                    else:
                        stale = True
                        issues.append("approved_visual_changed")
                current_mobile = {int(item.get("width", 0)): item for item in slide.get("mobile_paths", [])}
                for approved_mobile in snapshot.get("mobile_signatures", []):
                    width = int(approved_mobile.get("width", 0))
                    mobile_item = current_mobile.get(width)
                    mobile_path = _safe_current_asset(output_root, mobile_item.get("path")) if mobile_item else None
                    if not mobile_path:
                        stale = True
                        issues.append(f"approved_mobile_missing_{width}")
                        continue
                    if approved_mobile.get("source_sha256") == hero_approval._sha256(mobile_path):
                        continue
                    distance = hero_approval._visual_distance(
                        approved_mobile.get("source_visual_signature"),
                        hero_approval._visual_signature(mobile_path),
                    )
                    if distance <= 4.0:
                        notes.append(f"mobile_{width}_reencoded_visual_match")
                    else:
                        stale = True
                        issues.append(f"approved_mobile_changed_{width}")
                if slide.get("qa_status") != "PASS":
                    issues.append("qa_not_passed")
                if not stale:
                    selected_outputs = _copy_slide_set(output_root, slide, selected_root, artwork_id)
                else:
                    selected_outputs = []
            else:
                selected_outputs = []
            slide_results.append(
                {
                    **slide,
                    "decision_status": status,
                    "reason": decision.get("reason", ""),
                    "health": "STALE" if stale else "WARN" if issues else "PASS",
                    "issues": issues,
                    "notes": notes,
                    "selected_outputs": selected_outputs,
                }
            )
        all_approved = bool(slide_results) and all(item["decision_status"] == "APPROVED" for item in slide_results)
        release_safe = (
            catalog["mode"] == "release"
            and all_approved
            and all(item["health"] == "PASS" for item in slide_results)
            and all(item["readiness_status"] == "READY" for item in slide_results)
        )
        publication_outputs = []
        if release_safe:
            for item in slide_results:
                publication_outputs.extend(_copy_slide_set(output_root, item, approved_root, artwork_id))
            publication_cards += 1
        results.append(
            {
                "artwork_id": artwork_id,
                "slide_count": len(slide_results),
                "approved_count": sum(item["decision_status"] == "APPROVED" for item in slide_results),
                "fix_required_count": sum(item["decision_status"] == "FIX_REQUIRED" for item in slide_results),
                "in_review_count": sum(item["decision_status"] == "IN_REVIEW" for item in slide_results),
                "unreviewed_count": sum(item["decision_status"] == "UNREVIEWED" for item in slide_results),
                "stale_count": sum(item["health"] == "STALE" for item in slide_results),
                "all_approved": all_approved,
                "publication_ready": bool(publication_outputs),
                "publication_outputs": publication_outputs,
                "slides": slide_results,
            }
        )
    flat = [slide for artwork in results for slide in artwork["slides"]]
    approved_count = sum(slide["decision_status"] == "APPROVED" for slide in flat)
    fix_count = sum(slide["decision_status"] == "FIX_REQUIRED" for slide in flat)
    stale_count = sum(slide["health"] == "STALE" for slide in flat)
    status = "NEEDS_FIX" if fix_count or stale_count else "APPROVED" if flat and approved_count == len(flat) else "IN_REVIEW"
    summary = {
        "generator_version": generator_version,
        "generated_at": _now(),
        "mode": catalog["mode"],
        "status": status,
        "total_slides": len(flat),
        "approved_count": approved_count,
        "fix_required_count": fix_count,
        "in_review_count": sum(slide["decision_status"] == "IN_REVIEW" for slide in flat),
        "unreviewed_count": sum(slide["decision_status"] == "UNREVIEWED" for slide in flat),
        "stale_count": stale_count,
        "fully_approved_artworks": sum(artwork["all_approved"] for artwork in results),
        "publication_card_count": publication_cards,
        "selected_preview_directory": str(selected_root),
        "approved_directory": str(approved_root),
        "artworks": results,
    }
    hero_approval._atomic_json(output_root / "CARD_APPROVAL_STATUS.json", summary)
    return summary


def _thumbnail(path: Path, width: int) -> bytes:
    with Image.open(path) as source:
        image = source.convert("RGB")
        target_width = max(100, min(int(width), 520))
        target_height = max(134, int(target_width * 4 / 3))
        thumbnail = ImageOps.fit(image, (target_width, target_height), method=Image.Resampling.LANCZOS)
    buffer = io.BytesIO()
    thumbnail.save(buffer, format="JPEG", quality=82, optimize=True)
    return buffer.getvalue()


def _editor_html(token: str) -> str:
    return f"""<!doctype html><html lang='ru'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>HOLSTORY · Утверждение карточек</title><style>
:root{{--paper:#f1ede6;--card:#fffdfa;--ink:#413b35;--muted:#776e65;--gold:#a97a38;--line:#ded2c2;--ok:#2f7358;--warn:#a64f34;--review:#567188}}*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:14px/1.45 Segoe UI,Arial,sans-serif}}main{{max-width:1450px;margin:auto;padding:24px}}h1,h2,h3{{font-family:Georgia,serif;font-weight:500}}header{{display:flex;justify-content:space-between;align-items:end;gap:16px;position:sticky;top:0;z-index:10;background:#f1ede6ee;padding:12px 0 16px;backdrop-filter:blur(8px)}}.summary{{color:var(--muted)}}select,button,input{{font:inherit}}select,input{{border:1px solid var(--line);background:white;border-radius:9px;padding:9px}}details{{margin:18px 0;border-top:1px solid var(--line);padding-top:12px}}summary{{cursor:pointer;list-style:none;display:flex;justify-content:space-between;align-items:center;gap:14px}}summary::-webkit-details-marker{{display:none}}.progress{{color:var(--muted)}}.grid{{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin-top:14px}}article{{background:var(--card);border:1px solid var(--line);border-radius:17px;padding:11px;box-shadow:0 7px 22px #705b3b14}}article.approved{{border:3px solid var(--ok);padding:9px}}article.fix{{border:3px solid var(--warn);padding:9px}}article.review{{border:3px solid var(--review);padding:9px}}article.stale{{outline:4px solid #8e291f}}.desktop{{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:10px;background:#ddd}}.mobiles{{display:grid;grid-template-columns:repeat(3,1fr);gap:5px;margin:6px 0}}.mobiles img{{width:100%;aspect-ratio:3/4;object-fit:cover;border-radius:6px}}.title{{display:flex;justify-content:space-between;align-items:center;gap:8px}}.badges{{display:flex;gap:5px;flex-wrap:wrap;margin:7px 0}}.badge{{padding:4px 8px;border-radius:99px;background:#ece3d7;font-size:11px}}.badge.ok{{background:#dcece4;color:#215a42}}.badge.warn{{background:#f4ddd4;color:#7c3524}}.badge.review{{background:#dfe8ed;color:#405d70}}.comment{{width:100%;margin:5px 0 9px}}.actions{{display:grid;grid-template-columns:repeat(2,1fr);gap:6px}}button{{border:0;border-radius:9px;padding:9px;cursor:pointer;background:#e8ded1;color:#443d36}}button.approve{{background:var(--ok);color:white}}button.fix{{background:var(--warn);color:white}}button.review{{background:var(--review);color:white}}#toast{{position:fixed;right:18px;bottom:18px;background:#403a34;color:white;padding:12px 16px;border-radius:10px;display:none;z-index:20}}[hidden]{{display:none!important}}@media(max-width:900px){{main{{padding:12px}}header{{display:block}}header select{{margin-top:8px;width:100%}}.grid{{grid-template-columns:1fr}}summary{{display:block}}.progress{{margin-top:4px}}}}
</style></head><body><main><header><div><h1>Утверждение карточек</h1><div id='summary' class='summary'>Загрузка…</div></div><select id='filter' onchange='render()'><option value='all'>Все слайды</option><option value='unreviewed'>Не проверены</option><option value='review'>На проверке</option><option value='fix'>Исправить</option><option value='stale'>Изменились</option><option value='approved'>Утверждены</option></select></header><div id='app'></div></main><div id='toast'></div><script>
const TOKEN={json.dumps(token)};let MODEL=null;const esc=v=>String(v??'').replace(/[&<>"']/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}}[c]));const asset=(a,s,w)=>`/asset?artwork=${{encodeURIComponent(a)}}&slide=${{encodeURIComponent(s)}}&width=${{encodeURIComponent(w)}}`;
function toast(t){{const e=document.getElementById('toast');e.textContent=t;e.style.display='block';setTimeout(()=>e.style.display='none',2300)}}async function api(path,body){{const r=await fetch(path,{{method:'POST',headers:{{'Content-Type':'application/json','X-Card-Token':TOKEN}},body:JSON.stringify(body)}});const j=await r.json();if(!r.ok)throw Error(j.error||'Ошибка');return j}}
async function decide(a,s,status){{const reason=document.getElementById(`reason-${{a}}-${{s}}`).value;try{{MODEL=await api('/api/decision',{{artwork_id:a,slide_id:s,status,reason}});toast(status==='APPROVED'?'Слайд утверждён':status==='FIX_REQUIRED'?'Отмечен для исправления':'Оставлен на проверке');render()}}catch(e){{toast(e.message)}}}}async function clearOne(a,s){{try{{MODEL=await api('/api/clear',{{artwork_id:a,slide_id:s,reason:'Сброс статуса'}});toast('Статус сброшен');render()}}catch(e){{toast(e.message)}}}}
function visible(s,f){{return f==='all'||(f==='unreviewed'&&s.decision_status==='UNREVIEWED')||(f==='review'&&s.decision_status==='IN_REVIEW')||(f==='fix'&&s.decision_status==='FIX_REQUIRED')||(f==='stale'&&s.health==='STALE')||(f==='approved'&&s.decision_status==='APPROVED')}}
function render(){{if(!MODEL)return;const st=MODEL.approval,f=document.getElementById('filter').value;document.getElementById('summary').textContent=`${{st.mode.toUpperCase()}} · утверждено ${{st.approved_count}}/${{st.total_slides}} · исправить ${{st.fix_required_count}} · изменилось ${{st.stale_count}}`;document.getElementById('app').innerHTML=st.artworks.map(a=>{{const slides=a.slides.filter(s=>visible(s,f));if(!slides.length)return'';return `<details open><summary><h2>Картина ${{esc(a.artwork_id)}}</h2><div class='progress'>${{a.approved_count}}/${{a.slide_count}} утверждено · исправить ${{a.fix_required_count}}</div></summary><div class='grid'>${{slides.map(s=>{{const cls=s.health==='STALE'?'stale':s.decision_status==='APPROVED'?'approved':s.decision_status==='FIX_REQUIRED'?'fix':s.decision_status==='IN_REVIEW'?'review':'';const status=s.health==='STALE'?"<span class='badge warn'>Изменился после утверждения</span>":s.decision_status==='APPROVED'?"<span class='badge ok'>Утверждён</span>":s.decision_status==='FIX_REQUIRED'?"<span class='badge warn'>Исправить</span>":s.decision_status==='IN_REVIEW'?"<span class='badge review'>На проверке</span>":"<span class='badge'>Не проверен</span>";return `<article class='${{cls}}'><img class='desktop' loading='lazy' src='${{asset(a.artwork_id,s.slide_id,'desktop')}}'><div class='mobiles'>${{[320,375,430].map(w=>`<img loading='lazy' src='${{asset(a.artwork_id,s.slide_id,w)}}'>`).join('')}}</div><div class='title'><h3>${{esc(s.slide_id)}} · ${{esc(s.title)}}</h3></div><div class='badges'>${{status}}<span class='badge ${{s.qa_status==='PASS'?'ok':'warn'}}'>QA ${{esc(s.qa_status)}}</span><span class='badge'>Данные ${{esc(s.readiness_status)}}</span></div><input class='comment' id='reason-${{esc(a.artwork_id)}}-${{esc(s.slide_id)}}' placeholder='Комментарий' value='${{esc(s.reason)}}'><div class='actions'><button class='approve' onclick="decide('${{esc(a.artwork_id)}}','${{esc(s.slide_id)}}','APPROVED')">Утвердить</button><button class='fix' onclick="decide('${{esc(a.artwork_id)}}','${{esc(s.slide_id)}}','FIX_REQUIRED')">Исправить</button><button class='review' onclick="decide('${{esc(a.artwork_id)}}','${{esc(s.slide_id)}}','IN_REVIEW')">На проверке</button><button onclick="clearOne('${{esc(a.artwork_id)}}','${{esc(s.slide_id)}}')">Сбросить</button></div></article>`}}).join('')}}</div></details>`}}).join('')}}async function reload(){{try{{MODEL=await (await fetch('/api/state')).json();render()}}catch(e){{toast(e.message)}}}}reload();
</script></body></html>"""


class CardApprovalHandler(BaseHTTPRequestHandler):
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

    def _payload(self) -> dict:
        return {
            "state": load_state(self.root),
            "approval": refresh_card_approval_outputs(self.root, self.output_root),
        }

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
            self._json(self._payload())
            return
        if parsed.path == "/asset":
            try:
                query = parse_qs(parsed.query)
                artwork_id = query.get("artwork", [""])[0]
                slide_id = query.get("slide", [""])[0]
                width = query.get("width", ["desktop"])[0]
                slide = _find_slide(_load_catalog(self.output_root), artwork_id, slide_id)
                if width == "desktop":
                    path = _safe_current_asset(self.output_root, slide.get("source_path"))
                    thumb_width = 440
                else:
                    path = next(
                        (
                            _safe_current_asset(self.output_root, item.get("path"))
                            for item in slide.get("mobile_paths", [])
                            if int(item.get("width", 0)) == int(width)
                        ),
                        None,
                    )
                    thumb_width = 140
                if not path:
                    raise FileNotFoundError
                body = _thumbnail(path, thumb_width)
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "image/jpeg")
                self.send_header("Content-Length", str(len(body)))
                self.send_header("Cache-Control", "private, max-age=120")
                self.end_headers()
                self.wfile.write(body)
            except (ValueError, FileNotFoundError):
                self.send_error(HTTPStatus.NOT_FOUND)
            return
        self.send_error(HTTPStatus.NOT_FOUND)

    def do_POST(self) -> None:
        if self.headers.get("X-Card-Token") != self.token:
            self._json({"error": "Неверный локальный токен"}, HTTPStatus.FORBIDDEN)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length <= 0 or length > 16384:
                raise ValueError("Некорректный запрос")
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            artwork_id, slide_id = str(payload.get("artwork_id", "")), str(payload.get("slide_id", "")).zfill(2)
            _find_slide(_load_catalog(self.output_root), artwork_id, slide_id)
            if self.path == "/api/decision":
                set_decision(
                    self.root,
                    self.output_root,
                    artwork_id,
                    slide_id,
                    str(payload.get("status", "")),
                    str(payload.get("reason", "")),
                )
            elif self.path == "/api/clear":
                clear_decision(self.root, artwork_id, slide_id, str(payload.get("reason", "")))
            else:
                self._json({"error": "Неизвестная команда"}, HTTPStatus.NOT_FOUND)
                return
            self._json(self._payload())
        except (ValueError, OSError, json.JSONDecodeError) as error:
            self._json({"error": str(error)}, HTTPStatus.BAD_REQUEST)


def serve(root: Path, output_root: Path, port: int, open_browser: bool = True) -> None:
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    root = _validated_runtime_root(root)
    token = secrets.token_urlsafe(24)
    handler = type("ConfiguredCardApprovalHandler", (CardApprovalHandler,), {})
    handler.root, handler.output_root, handler.token = root, output_root, token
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
    print(f"Card Approval Center: {url}")
    print("Центр доступен только на этом компьютере. Для остановки нажмите Ctrl+C.")
    if open_browser:
        threading.Timer(0.4, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="HOLSTORY local card approval center")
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
    parser.add_argument("--port", type=int, default=8865)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--decision", nargs=3, metavar=("ARTWORK", "SLIDE", "STATUS"))
    parser.add_argument("--reason", default="")
    parser.add_argument("--clear", nargs=2, metavar=("ARTWORK", "SLIDE"))
    parser.add_argument("--refresh", action="store_true")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    runtime_config.enforce_stabilization_execution_lock(validate_config_only=False)
    runtime_root, _ = runtime_config.select_runtime_root(
        source_root=ROOT,
        explicit=args.runtime_root or None,
    )
    output_root = hero_approval._find_output_root(runtime_root, args.output or None)
    if args.decision:
        set_decision(runtime_root, output_root, args.decision[0], args.decision[1], args.decision[2], args.reason)
        print(json.dumps(refresh_card_approval_outputs(runtime_root, output_root), ensure_ascii=False, indent=2))
        return
    if args.clear:
        clear_decision(runtime_root, args.clear[0], args.clear[1], args.reason)
        print(json.dumps(refresh_card_approval_outputs(runtime_root, output_root), ensure_ascii=False, indent=2))
        return
    if args.refresh:
        print(json.dumps(refresh_card_approval_outputs(runtime_root, output_root), ensure_ascii=False, indent=2))
        return
    serve(runtime_root, output_root, args.port, not args.no_browser)


if __name__ == "__main__":
    raise SystemExit(runtime_config.run_cli_safely(main))
