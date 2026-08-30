from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import stat
import sys
from typing import Iterable


class ContinuityError(ValueError):
    """A fixed, value-free continuity-memory validation failure."""

    __slots__ = ("code",)

    def __init__(self, code: str) -> None:
        self.code = code
        super().__init__(code)


class RedactedArgumentParser(argparse.ArgumentParser):
    def error(self, _message: str) -> None:
        raise ContinuityError(ARGUMENTS_INVALID)


VERSION = "2.3"
DEFAULT_ROOT = Path(__file__).resolve().parents[1]
MAX_DOCUMENT_BYTES = 2 * 1024 * 1024
MAX_INDEXED_FILES = 512

ARGUMENTS_INVALID = "CM001_ARGUMENTS_INVALID"
ROOT_INVALID = "CM002_ROOT_INVALID"
DOCUMENT_INVALID = "CM003_DOCUMENT_INVALID"
DECISION_INDEX_INVALID = "CM004_DECISION_INDEX_INVALID"
REPORT_INDEX_INVALID = "CM005_REPORT_INDEX_INVALID"
STATE_CONSISTENCY_INVALID = "CM006_STATE_CONSISTENCY_INVALID"
SECURITY_POLICY_INVALID = "CM007_SECURITY_POLICY_INVALID"
UNEXPECTED_FAILURE = "CM008_UNEXPECTED_FAILURE"

ROOT_DOCUMENTS = (
    "AGENTS.md",
    "START_HERE.md",
    "CURRENT_STATE.md",
    "DATA_SOURCES.md",
    "CHANGELOG.md",
    "decisions/README.md",
    "HOLSTORY_AI_KNOWLEDGE/README_HOLSTORY_PROJECT_KNOWLEDGE.md",
)
ACTIVE_SECURITY_DOCUMENTS = (
    "AGENTS.md",
    "START_HERE.md",
    "CURRENT_STATE.md",
    "DATA_SOURCES.md",
    "CHANGELOG.md",
    "decisions/README.md",
    "HOLSTORY_AI_KNOWLEDGE/README_HOLSTORY_PROJECT_KNOWLEDGE.md",
    "stabilization/README.md",
    "stabilization/KNOWN_GAPS.md",
)
ALLOWED_DECISION_STATUSES = frozenset(
    {
        "ACCEPTED",
        "ACCEPTED_CONTRACT",
        "USER_CONFIRMED",
        "USER_CONFIRMED_ACTIVE",
        "USER_CONFIRMED_COMPLETED",
        "ACCEPTED_EXECUTION_RESULT",
    }
)
ALLOWED_STATUS_SUFFIXES = frozenset(
    {
        "",
        "<br>",
        " under `2026-08-09-delegated-stabilization-autonomy.md`",
        " under `2026-08-09-delegated-stabilization-autonomy.md`<br>",
        " under delegated stabilization authority<br>",
        " under delegated stabilization autonomy",
        " by direct user authorization<br>",
    }
)
ALLOWED_MULTILINE_STATUS_CONTINUATION = (
    "\n`2026-08-09-delegated-stabilization-autonomy.md`<br>\n"
)
DECISION_NAME = re.compile(r"^20\d{2}-\d{2}-\d{2}-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
DECISION_INDEX_ENTRY = re.compile(r"^- `([^`/\\]+\.md)`$", re.MULTILINE)
DECISION_DATE = re.compile(
    r"^(?:Date|Decision date|Дата решения):\s*(20\d{2}-\d{2}-\d{2})(?:<br>)?$",
    re.MULTILINE,
)
STATUS_TOKEN = re.compile(
    r"^(?:Status|Статус):\s*(?:`([A-Z][A-Z_]*)`|([A-Z][A-Z_]*))(.*)$",
    re.MULTILINE,
)
REPORT_REFERENCE = re.compile(r"`(PHASE_[A-Z0-9_]+_20\d{2}-\d{2}-\d{2}\.md)`")
REPORT_NAME = re.compile(
    r"^PHASE_(\d+)(?:_(\d+))?_[A-Z0-9_]+_20\d{2}-\d{2}-\d{2}\.md$"
)
_WINDOWS_USER_PATH = r"[A-Z]:\\" + "Users" + r"\\[^\\\s]+"
_LINUX_USER_PATH = "/" + "home" + r"/[^/\s]+"
_MAC_USER_PATH = "/" + "Users" + r"/[^/\s]+"
MACHINE_PATH = re.compile(
    "(?i)(?:" + "|".join((_WINDOWS_USER_PATH, _LINUX_USER_PATH, _MAC_USER_PATH)) + ")"
)
HIGH_CONFIDENCE_SECRET_PATTERNS = (
    re.compile(rb"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----", re.I),
    re.compile(rb"\bAKIA[0-9A-Z]{16}\b"),
    re.compile(rb"\bASIA[0-9A-Z]{16}\b"),
    re.compile(rb"\bgh[pousr]_[A-Za-z0-9]{20,}\b"),
    re.compile(rb"\bgithub_pat_[A-Za-z0-9_]{20,}\b"),
    re.compile(rb"\bsk-[A-Za-z0-9]{20,}\b"),
    re.compile(rb"\bxox[baprs]-[A-Za-z0-9-]{10,}\b"),
    re.compile(
        rb"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b"
    ),
    re.compile(rb"https?://[^\s/:]+:[^\s/@]+@", re.I),
)


def _error(code: str) -> ContinuityError:
    return ContinuityError(code)


def _resolve_root(path: Path) -> Path:
    try:
        root = path.resolve(strict=True)
    except (OSError, RuntimeError):
        raise _error(ROOT_INVALID) from None
    if not root.is_dir() or root.is_symlink():
        raise _error(ROOT_INVALID)
    return root


def _relative_parts(relative: str) -> tuple[str, ...]:
    if type(relative) is not str or not relative or "\\" in relative or "\x00" in relative:
        raise _error(DOCUMENT_INVALID)
    parts = tuple(relative.split("/"))
    if any(part in {"", ".", ".."} or part.endswith((" ", ".")) for part in parts):
        raise _error(DOCUMENT_INVALID)
    return parts


def _contained_regular_file(root: Path, relative: str) -> Path:
    target = root.joinpath(*_relative_parts(relative))
    try:
        resolved = target.resolve(strict=True)
        resolved.relative_to(root)
        mode = os.lstat(target).st_mode
    except (OSError, RuntimeError, ValueError):
        raise _error(DOCUMENT_INVALID) from None
    if target.is_symlink() or not stat.S_ISREG(mode):
        raise _error(DOCUMENT_INVALID)
    return resolved


def _read_document(root: Path, relative: str) -> tuple[str, bytes]:
    path = _contained_regular_file(root, relative)
    try:
        size = path.stat().st_size
        if size <= 0 or size > MAX_DOCUMENT_BYTES:
            raise _error(DOCUMENT_INVALID)
        data = path.read_bytes()
        if len(data) != size or b"\x00" in data or not data.endswith(b"\n"):
            raise _error(DOCUMENT_INVALID)
        text = data.decode("utf-8")
    except ContinuityError:
        raise
    except (OSError, UnicodeError):
        raise _error(DOCUMENT_INVALID) from None
    if any(line.rstrip(" \t") != line for line in text.splitlines()):
        raise _error(DOCUMENT_INVALID)
    return text, data


def _direct_markdown_names(root: Path, directory: str) -> tuple[str, ...]:
    folder = root / directory
    try:
        resolved = folder.resolve(strict=True)
        resolved.relative_to(root)
        entries = list(folder.iterdir())
    except (OSError, RuntimeError, ValueError):
        raise _error(DOCUMENT_INVALID) from None
    names = [entry.name for entry in entries if entry.is_file() and entry.suffix == ".md"]
    if not names or len(names) > MAX_INDEXED_FILES:
        raise _error(DOCUMENT_INVALID)
    keys = [name.casefold() for name in names]
    if len(keys) != len(set(keys)):
        raise _error(DOCUMENT_INVALID)
    return tuple(sorted(names))


def _decision_status(text: str) -> str:
    matches = tuple(STATUS_TOKEN.finditer(text))
    if len(matches) != 1:
        raise _error(DECISION_INDEX_INVALID)
    match = matches[0]
    status = match.group(1) or match.group(2)
    if status not in ALLOWED_DECISION_STATUSES:
        raise _error(DECISION_INDEX_INVALID)
    suffix = match.group(3)
    if suffix == " under":
        if not text.startswith(ALLOWED_MULTILINE_STATUS_CONTINUATION, match.end()):
            raise _error(DECISION_INDEX_INVALID)
    elif suffix not in ALLOWED_STATUS_SUFFIXES:
        raise _error(DECISION_INDEX_INVALID)
    return status


def _validate_decisions(root: Path, index_text: str) -> tuple[int, tuple[str, ...]]:
    indexed = tuple(DECISION_INDEX_ENTRY.findall(index_text))
    if not indexed or len(indexed) != len(set(indexed)):
        raise _error(DECISION_INDEX_INVALID)
    actual = tuple(
        name
        for name in _direct_markdown_names(root, "decisions")
        if name != "README.md"
    )
    if sorted(indexed) != sorted(actual):
        raise _error(DECISION_INDEX_INVALID)
    for name in actual:
        if not DECISION_NAME.fullmatch(name):
            raise _error(DECISION_INDEX_INVALID)
        text, _data = _read_document(root, f"decisions/{name}")
        first_line = text.splitlines()[0]
        if re.fullmatch(r"#\s+\S.*", first_line) is None:
            raise _error(DECISION_INDEX_INVALID)
        dates = tuple(DECISION_DATE.findall(text))
        if len(dates) != 1 or dates[0] != name[:10]:
            raise _error(DECISION_INDEX_INVALID)
        status = _decision_status(text)
        if status == "ACCEPTED_CONTRACT" and not re.search(
            r"^Implementation state:\s*`CANDIDATE(?:\s*/[^`]*)?`",
            text,
            re.MULTILINE,
        ):
            raise _error(DECISION_INDEX_INVALID)
    return len(actual), actual


def _report_endpoint(name: str) -> int:
    match = REPORT_NAME.fullmatch(name)
    if match is None:
        raise _error(REPORT_INDEX_INVALID)
    return max(int(value) for value in match.groups() if value is not None)


def _validate_reports(root: Path, stabilization_readme: str) -> tuple[int, int]:
    referenced = tuple(REPORT_REFERENCE.findall(stabilization_readme))
    if not referenced or len(referenced) != len(set(referenced)):
        raise _error(REPORT_INDEX_INVALID)
    actual = tuple(
        name
        for name in _direct_markdown_names(root, "stabilization")
        if name.startswith("PHASE_")
    )
    if sorted(referenced) != sorted(actual):
        raise _error(REPORT_INDEX_INVALID)
    endpoints = tuple(_report_endpoint(name) for name in actual)
    latest = max(endpoints)
    status = re.search(
        r"PHASE_(\d+)_[A-Z0-9_]+\s*/\s*RELEASE_BLOCKED",
        stabilization_readme,
    )
    if status is None or int(status.group(1)) != latest:
        raise _error(STATE_CONSISTENCY_INVALID)
    for name in actual:
        text, _data = _read_document(root, f"stabilization/{name}")
        if not text.startswith(("# Phase ", "# Phases ")):
            raise _error(REPORT_INDEX_INVALID)
    return len(actual), latest


def _require_order(text: str, tokens: Iterable[str]) -> None:
    positions = [text.find(token) for token in tokens]
    if (
        any(position < 0 for position in positions)
        or positions != sorted(positions)
        or len(set(positions)) != len(positions)
    ):
        raise _error(STATE_CONSISTENCY_INVALID)


def _validate_active_state(documents: dict[str, str], latest_phase: int) -> None:
    agents = documents["AGENTS.md"]
    start = documents["START_HERE.md"]
    current = documents["CURRENT_STATE.md"]
    data = documents["DATA_SOURCES.md"]
    knowledge = documents[
        "HOLSTORY_AI_KNOWLEDGE/README_HOLSTORY_PROJECT_KNOWLEDGE.md"
    ]
    stabilization = documents["stabilization/README.md"]

    if (
        "## Mandatory secret-safety policy" not in agents
        or "## Mandatory project-continuity protocol" not in agents
    ):
        raise _error(SECURITY_POLICY_INVALID)
    _require_order(
        start,
        ("`AGENTS.md`", "`CURRENT_STATE.md`", "`DATA_SOURCES.md`", "`decisions/README.md`"),
    )
    if "HOLSTORY_PROJECT_CONTINUITY_MANIFEST_v1.16.md" not in start:
        raise _error(STATE_CONSISTENCY_INVALID)
    _require_order(
        knowledge,
        (
            "HOLSTORY_PROJECT_CONTINUITY_MANIFEST_v1.16.md",
            "HOLSTORY_KNOWLEDGE_INDEX_v1.10.md",
            "HOLSTORY_Production_Rules_v1.8.md",
            "HOLSTORY_Production_Rules_v1.9.md",
            "HOLSTORY_Production_Rules_v1.10.md",
            "HOLSTORY_SEO_Standard_v1.3.md",
            "HOLSTORY_SEO_Standard_v1.4.md",
            "HOLSTORY_SEO_Standard_v1.5.md",
            "HOLSTORY_Card_QA_Checklist_v1.4.md",
            "HOLSTORY_Card_QA_Checklist_v1.5.md",
            "HOLSTORY_Card_QA_Checklist_v1.6.md",
        ),
    )
    required_current = (
        "Lifecycle state: `STABILIZATION`",
        "Release state: `BLOCKED`",
        "## What already works",
        "## What is not production-ready",
        "## Immediate stabilization priority",
        "15 selected artworks",
        "90 artwork-size records",
        "240 Media Master assets",
        "`14/90` exact WB matches",
        "`76/90` unassigned",
        "10 shared cards",
        "one slide 06",
        "factual product depth is also exactly 1 cm",
        "decisions/2026-08-11-product-depth-one-cm-correction.md",
        "Назначение подарка",
        "Особенности картины",
        "ровно по `3`",
        "с креплением",
        "фильтр HOLSTORY",
        "Высокая детализация изображения",
        "на подрамнике",
        "без жёсткого",
        "`30–60`",
        "`20–30`",
        "`10–20`",
    )
    if any(token not in current for token in required_current):
        raise _error(STATE_CONSISTENCY_INVALID)
    required_data = (
        "Status: accepted for the current card-generator scope",
        "15 artworks;",
        "90 vertical artwork-size records;",
        "14 exact WB matches;",
        "76 WB articles not yet assigned.",
        "Preserve the complete seller article exactly. Match that exact value first.",
        "Never invent a missing WB article or barcode.",
        "decisions/2026-08-11-product-depth-one-cm-correction.md",
        "both are exactly `1 cm`",
        "Назначение подарка",
        "Особенности картины",
        "ровно тремя",
        "с креплением",
        "внутренним фильтром HOLSTORY",
        "Высокая детализация изображения",
        "на подрамнике",
        "recovered_seo_documents_v1.json",
        "recovered_seo_documents_v2.json",
        "не имеет жёсткого",
        "`30–60`",
        "`20–30`",
        "`10–20`",
    )
    if any(token not in data for token in required_data):
        raise _error(STATE_CONSISTENCY_INVALID)
    if f"PHASE_{latest_phase}_" not in stabilization or "RELEASE_BLOCKED" not in stabilization:
        raise _error(STATE_CONSISTENCY_INVALID)


def _validate_authority_records(root: Path) -> None:
    media, _ = _read_document(
        root, "decisions/2026-08-09-media-master-and-sku-package.md"
    )
    product, _ = _read_document(
        root, "decisions/2026-08-09-product-data-authority.md"
    )
    groups, _ = _read_document(
        root, "decisions/2026-08-09-group-profile-system.md"
    )
    depth, _ = _read_document(
        root, "decisions/2026-08-11-product-depth-one-cm-correction.md"
    )
    commercial, _ = _read_document(
        root,
        "decisions/2026-08-30-size-specific-passports-seo-groups-neighbors.md",
    )
    required_media = (
        "10 shared visual cards",
        "six size-specific versions of logical slide `06`",
        "total Media Master: 16 assets per artwork-format",
        "assemble exactly 11 cards",
        "15 × 16 = 240 Media Master assets",
    )
    required_product = (
        "Upload Excel files are the sole authority",
        "joined only by an exact full seller-article match",
        "Missing WB identifiers remain unassigned; they are never invented.",
    )
    required_depth = (
        "`1.7 cm` product depth does not exist",
        "`source_band_cm_each_side = 1`",
        "`product_depth_cm = 1`",
        "supersedes only the `1.7 cm` thickness/depth assertion",
        "Release remains `BLOCKED`",
    )
    required_commercial = (
        "Manifest `v1.16` и Knowledge Index `v1.10`",
        "Production Rules `v1.8` → `v1.9` → `v1.10`",
        "SEO Standard `v1.3` → `v1.4` → `v1.5`",
        "Card QA Checklist `v1.4` → `v1.5` → `v1.6`",
        "`pipeline/recovered_seo_documents_v1.json`",
        "`pipeline/recovered_seo_documents_v2.json`",
        "`Назначение подарка`",
        "`Повод`",
        "`Особенности картины`",
        "ровно по `3`",
        "`с креплением`",
        "контролируемого словаря",
        "`Высокая детализация изображения`",
        "Смысловые дубли нельзя ставить вместе",
        "предпочтительно `28` картин",
        "допустимый максимум — `30` картин",
        "покрытие уровней `A–D`",
        "не имеет жёсткого",
        "`30–60`",
        "`20–30`",
        "`10–20`",
        "Текущая версия `1.4`",
        "типа `КИ`",
        "эти ветки остаются fail-closed",
    )
    if (
        any(token not in media for token in required_media)
        or any(token not in product for token in required_product)
        or any(token not in depth for token in required_depth)
        or any(token not in commercial for token in required_commercial)
    ):
        raise _error(STATE_CONSISTENCY_INVALID)
    assignments = re.findall(
        r"^\| `GP-[^`]+` \| ([0-9, ]+) \|$", groups, re.MULTILINE
    )
    artwork_ids: list[str] = []
    for assignment in assignments:
        values = [value.strip() for value in assignment.split(",")]
        if not values or any(not value.isdigit() for value in values):
            raise _error(STATE_CONSISTENCY_INVALID)
        artwork_ids.extend(values)
    if len(assignments) != 3 or len(artwork_ids) != 15 or len(set(artwork_ids)) != 15:
        raise _error(STATE_CONSISTENCY_INVALID)


def _validate_security(documents: dict[str, tuple[str, bytes]]) -> None:
    for text, data in documents.values():
        if MACHINE_PATH.search(text):
            raise _error(SECURITY_POLICY_INVALID)
        if any(pattern.search(data) for pattern in HIGH_CONFIDENCE_SECRET_PATTERNS):
            raise _error(SECURITY_POLICY_INVALID)


def validate_continuity_memory(root: Path) -> dict[str, object]:
    repository = _resolve_root(root)
    root_documents: dict[str, str] = {}
    security_documents: dict[str, tuple[str, bytes]] = {}
    for relative in ROOT_DOCUMENTS:
        text, data = _read_document(repository, relative)
        root_documents[relative] = text
        if relative in ACTIVE_SECURITY_DOCUMENTS:
            security_documents[relative] = (text, data)

    decision_count, decision_names = _validate_decisions(
        repository, root_documents["decisions/README.md"]
    )
    for name in decision_names:
        relative = f"decisions/{name}"
        security_documents[relative] = _read_document(repository, relative)

    for relative in ("stabilization/README.md", "stabilization/KNOWN_GAPS.md"):
        text, data = _read_document(repository, relative)
        root_documents[relative] = text
        security_documents[relative] = (text, data)

    report_count, latest_phase = _validate_reports(
        repository, root_documents["stabilization/README.md"]
    )
    _validate_active_state(root_documents, latest_phase)
    _validate_authority_records(repository)
    _validate_security(security_documents)
    return {
        "version": VERSION,
        "status": "PASS_NO_WRITE",
        "root_document_count": len(ROOT_DOCUMENTS),
        "decision_count": decision_count,
        "stabilization_report_count": report_count,
        "latest_phase": latest_phase,
        "security_scanned_document_count": len(security_documents),
        "decision_index_complete": True,
        "report_index_complete": True,
        "release_block_consistent": True,
        "authority_fact_consistent": True,
        "knowledge_entrypoint_current": True,
        "commercial_passport_rule_chain_consistent": True,
        "mutation_allowed": False,
        "release_allowed": False,
    }


def _parser() -> RedactedArgumentParser:
    parser = RedactedArgumentParser(
        description="Validate HMOS durable project memory without writes",
        allow_abbrev=False,
    )
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    return parser


def _main(argv: list[str] | None) -> int:
    args = _parser().parse_args(argv)
    result = validate_continuity_memory(args.root)
    print(json.dumps(result, ensure_ascii=True, sort_keys=True, separators=(",", ":")))
    return 0


def main(argv: list[str] | None = None) -> int:
    try:
        return _main(argv)
    except ContinuityError as error:
        print(
            json.dumps(
                {"status": "BLOCKED", "code": error.code},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        return 2
    except Exception:
        print(
            json.dumps(
                {"status": "BLOCKED", "code": UNEXPECTED_FAILURE},
                sort_keys=True,
                separators=(",", ":"),
            ),
            file=sys.stderr,
        )
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
