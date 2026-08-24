"""Path-free, no-effect manual visual-QA evidence for locked validation."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


VERSION = "8.0"
STATUS_PILOT_PASS = "PILOT_PASS_BATCH_VISUAL_QA_INCOMPLETE"
ARTWORK_ID = "1042"
PREVIEW_RECEIPT_SHA256 = (
    "614ae688027d86b876fa354ed12c463b7752b5ecb907a5e1b8c5b78e117f6e69"
)
VISUAL_QA_RECORD_SHA256 = (
    "004a38da0504acc530fbc61526a44e19121cb8d205a1e0289edef8845badee6d"
)
REQUIRED_SLIDES = 11
REVIEWED_SLIDES = 11
BLOCKER_CODES = (
    "BATCH_VISUAL_QA_INCOMPLETE",
)
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class ManualVisualQaError(ValueError):
    """Fixed-code failure at the manual visual-QA evidence boundary."""

    def __init__(self, code: str = "MVQ001_PLAN_INVALID") -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True, slots=True)
class ManualVisualQaPlan:
    version: str
    status: str
    artwork_id: str
    preview_receipt_sha256: str
    visual_qa_record_sha256: str
    reviewed_slides: int
    required_slides: int
    blocker_codes: tuple[str, ...]
    pilot_visual_ready: bool
    batch_visual_qa_complete: bool
    configuration_changes_applied: bool
    new_preview_executed: bool
    render_executed: bool
    ocr_executed: bool
    wb_action_executed: bool
    release_executed: bool
    push_executed: bool
    _commitment_sha256: str


def _payload(plan: ManualVisualQaPlan) -> dict[str, object]:
    return {
        "version": plan.version,
        "status": plan.status,
        "artwork_id": plan.artwork_id,
        "preview_receipt_sha256": plan.preview_receipt_sha256,
        "visual_qa_record_sha256": plan.visual_qa_record_sha256,
        "reviewed_slides": plan.reviewed_slides,
        "required_slides": plan.required_slides,
        "blocker_codes": list(plan.blocker_codes),
        "pilot_visual_ready": plan.pilot_visual_ready,
        "batch_visual_qa_complete": plan.batch_visual_qa_complete,
        "configuration_changes_applied": plan.configuration_changes_applied,
        "new_preview_executed": plan.new_preview_executed,
        "render_executed": plan.render_executed,
        "ocr_executed": plan.ocr_executed,
        "wb_action_executed": plan.wb_action_executed,
        "release_executed": plan.release_executed,
        "push_executed": plan.push_executed,
    }


def _commitment(payload: dict[str, object]) -> str:
    encoded = json.dumps(
        payload,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")
    return hashlib.sha256(encoded).hexdigest()


def accepted_artwork_1042_visual_qa() -> ManualVisualQaPlan:
    """Return the exact accepted pilot-pass observation without file access."""

    values = {
        "version": VERSION,
        "status": STATUS_PILOT_PASS,
        "artwork_id": ARTWORK_ID,
        "preview_receipt_sha256": PREVIEW_RECEIPT_SHA256,
        "visual_qa_record_sha256": VISUAL_QA_RECORD_SHA256,
        "reviewed_slides": REVIEWED_SLIDES,
        "required_slides": REQUIRED_SLIDES,
        "blocker_codes": BLOCKER_CODES,
        "pilot_visual_ready": True,
        "batch_visual_qa_complete": False,
        "configuration_changes_applied": True,
        "new_preview_executed": True,
        "render_executed": True,
        "ocr_executed": False,
        "wb_action_executed": False,
        "release_executed": False,
        "push_executed": False,
    }
    provisional = ManualVisualQaPlan(**values, _commitment_sha256="0" * 64)
    return ManualVisualQaPlan(
        **values,
        _commitment_sha256=_commitment(_payload(provisional)),
    )


def validate_manual_visual_qa_plan(
    plan: ManualVisualQaPlan,
) -> ManualVisualQaPlan:
    """Accept only the exact reviewed pilot-pass observation and fixed shapes."""

    try:
        valid = (
            type(plan) is ManualVisualQaPlan
            and type(plan.version) is str
            and plan.version == VERSION
            and type(plan.status) is str
            and plan.status == STATUS_PILOT_PASS
            and type(plan.artwork_id) is str
            and plan.artwork_id == ARTWORK_ID
            and type(plan.preview_receipt_sha256) is str
            and _HEX64.fullmatch(plan.preview_receipt_sha256) is not None
            and plan.preview_receipt_sha256 == PREVIEW_RECEIPT_SHA256
            and type(plan.visual_qa_record_sha256) is str
            and _HEX64.fullmatch(plan.visual_qa_record_sha256) is not None
            and plan.visual_qa_record_sha256 == VISUAL_QA_RECORD_SHA256
            and type(plan.reviewed_slides) is int
            and plan.reviewed_slides == REVIEWED_SLIDES
            and type(plan.required_slides) is int
            and plan.required_slides == REQUIRED_SLIDES
            and type(plan.blocker_codes) is tuple
            and all(type(code) is str for code in plan.blocker_codes)
            and plan.blocker_codes == BLOCKER_CODES
            and type(plan.pilot_visual_ready) is bool
            and plan.pilot_visual_ready is True
            and type(plan.batch_visual_qa_complete) is bool
            and plan.batch_visual_qa_complete is False
            and type(plan.configuration_changes_applied) is bool
            and plan.configuration_changes_applied is True
            and type(plan.new_preview_executed) is bool
            and plan.new_preview_executed is True
            and type(plan.render_executed) is bool
            and plan.render_executed is True
            and type(plan.ocr_executed) is bool
            and plan.ocr_executed is False
            and type(plan.wb_action_executed) is bool
            and plan.wb_action_executed is False
            and type(plan.release_executed) is bool
            and plan.release_executed is False
            and type(plan.push_executed) is bool
            and plan.push_executed is False
            and type(plan._commitment_sha256) is str
            and _HEX64.fullmatch(plan._commitment_sha256) is not None
            and plan._commitment_sha256 == _commitment(_payload(plan))
        )
    except Exception:
        valid = False
    if not valid:
        raise ManualVisualQaError()
    return plan


def safe_manual_visual_qa_summary(
    plan: ManualVisualQaPlan,
) -> dict[str, object]:
    """Return a fixed path-free summary that cannot unlock execution."""

    validated = validate_manual_visual_qa_plan(plan)
    return {
        "status": "PILOT_PASS_BATCH_BLOCKED",
        "manual_status": validated.status,
        "artwork_id": validated.artwork_id,
        "preview_receipt_sha256": validated.preview_receipt_sha256,
        "visual_qa_record_sha256": validated.visual_qa_record_sha256,
        "reviewed_slides": validated.reviewed_slides,
        "required_slides": validated.required_slides,
        "blocker_count": len(validated.blocker_codes),
        "pilot_visual_ready": True,
        "batch_visual_qa_complete": False,
        "configuration_changes_applied": True,
        "new_preview_executed": True,
        "render_executed": True,
        "ocr_executed": False,
        "wb_action_executed": False,
        "release_executed": False,
        "push_executed": False,
    }
