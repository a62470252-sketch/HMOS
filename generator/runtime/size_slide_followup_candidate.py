"""Pure exact blueprint for the slide-06 follow-up activated without render."""

from __future__ import annotations

from dataclasses import dataclass
import hashlib
import json
import re


VERSION = "1.0"
STATUS = "CANDIDATE_NOT_ACTIVE"
CANVAS_PX = (1086, 1448)
PRODUCTION_CANVAS_PX = (1200, 1600)
MOBILE_WIDTHS = (320, 375, 430)
CANONICAL_SIZES = (
    "28×35",
    "35×44",
    "44×55",
    "55×70",
    "80×100",
    "100×120",
)
TITLE = "Шесть размеров"
SELECTED_BADGE = "ВЫБРАННЫЙ РАЗМЕР"
MISSING_SKU_STATUS = "Артикул выбранного размера появится после регистрации SKU"
TITLE_RECT = (60, 60, 850, 250)
CARD_ZONE = (44, 340, 1042, 1160)
STATUS_RECT = (120, 1190, 966, 1305)
TITLE_SEMANTIC_RECT = (66, 66, 940, 276)
STATUS_SEMANTIC_RECT = (133, 1315, 1067, 1442)
EXPECTED_TEMPLATE_SHA256 = (
    "0ea5aef8fa85ffbd78e5e22bdb8f1e836a75bffce62ba1d67ca6f0cbeb172fcf"
)
EXPECTED_TEMPLATE_PATH = (
    "layered_templates/06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png"
)
_HEX64 = re.compile(r"^[0-9a-f]{64}$")


class SizeSlideCandidateError(ValueError):
    """Fixed-code failure for malformed or mutated candidate plans."""

    def __init__(self, code: str = "SSC001_CANDIDATE_INVALID") -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True, slots=True)
class CardPlacement:
    size: str
    rect: tuple[int, int, int, int]
    selected: bool


@dataclass(frozen=True, slots=True)
class SizeSlideCandidatePlan:
    version: str
    status: str
    canvas_px: tuple[int, int]
    title: str
    title_rect: tuple[int, int, int, int]
    cards: tuple[CardPlacement, ...]
    status_text: str
    status_rect: tuple[int, int, int, int]
    template_sha256: str
    seller_articles_displayed: bool
    wb_articles_displayed: bool
    barcodes_displayed: bool
    sku_fallbacks_displayed: bool
    active_configuration_changed: bool
    preview_execution_allowed: bool
    render_execution_allowed: bool
    fast_workers_allowed: bool
    wb_action_allowed: bool
    release_execution_allowed: bool
    push_allowed: bool
    _commitment_sha256: str


def _rectangles_overlap(
    first: tuple[int, int, int, int],
    second: tuple[int, int, int, int],
) -> bool:
    return not (
        first[2] <= second[0]
        or second[2] <= first[0]
        or first[3] <= second[1]
        or second[3] <= first[1]
    )


def _scaled_rect(
    rect: tuple[int, int, int, int],
    *,
    source: tuple[int, int],
    target: tuple[int, int],
) -> tuple[int, int, int, int]:
    return (
        int(round(rect[0] * target[0] / source[0])),
        int(round(rect[1] * target[1] / source[1])),
        int(round(rect[2] * target[0] / source[0])),
        int(round(rect[3] * target[1] / source[1])),
    )


def _card_placements(selected_size: str) -> tuple[CardPlacement, ...]:
    if type(selected_size) is not str or selected_size not in CANONICAL_SIZES:
        raise SizeSlideCandidateError()
    left, top, right, bottom = CARD_ZONE
    columns = 4
    rows = 2
    gap_x = 18
    gap_y = 18
    card_width = (right - left - gap_x * (columns - 1)) // columns
    inner_top = top + 18
    inner_bottom = bottom - 18
    card_height = (inner_bottom - inner_top - gap_y * (rows - 1)) // rows
    cards: list[CardPlacement] = []
    for index, size in enumerate(CANONICAL_SIZES):
        row, column = divmod(index, columns)
        row_count = min(columns, len(CANONICAL_SIZES) - row * columns)
        row_width = row_count * card_width + gap_x * (row_count - 1)
        row_left = (CANVAS_PX[0] - row_width) // 2
        x0 = row_left + column * (card_width + gap_x)
        y0 = inner_top + row * (card_height + gap_y)
        cards.append(
            CardPlacement(
                size=size,
                rect=(x0, y0, x0 + card_width, y0 + card_height),
                selected=size == selected_size,
            )
        )
    return tuple(cards)


def _payload(plan: SizeSlideCandidatePlan) -> dict[str, object]:
    return {
        "version": plan.version,
        "status": plan.status,
        "canvas_px": list(plan.canvas_px),
        "title": plan.title,
        "title_rect": list(plan.title_rect),
        "cards": [
            {
                "size": card.size,
                "rect": list(card.rect),
                "selected": card.selected,
            }
            for card in plan.cards
        ],
        "status_text": plan.status_text,
        "status_rect": list(plan.status_rect),
        "template_sha256": plan.template_sha256,
        "seller_articles_displayed": plan.seller_articles_displayed,
        "wb_articles_displayed": plan.wb_articles_displayed,
        "barcodes_displayed": plan.barcodes_displayed,
        "sku_fallbacks_displayed": plan.sku_fallbacks_displayed,
        "active_configuration_changed": plan.active_configuration_changed,
        "preview_execution_allowed": plan.preview_execution_allowed,
        "render_execution_allowed": plan.render_execution_allowed,
        "fast_workers_allowed": plan.fast_workers_allowed,
        "wb_action_allowed": plan.wb_action_allowed,
        "release_execution_allowed": plan.release_execution_allowed,
        "push_allowed": plan.push_allowed,
    }


def _commitment(payload: dict[str, object]) -> str:
    encoded = json.dumps(
        payload,
        ensure_ascii=True,
        sort_keys=True,
        separators=(",", ":"),
    ).encode("ascii")
    return hashlib.sha256(encoded).hexdigest()


def plan_size_slide_followup(
    selected_size: str = CANONICAL_SIZES[0],
) -> SizeSlideCandidatePlan:
    """Return the exact non-active layout candidate without file or pixel access."""

    values = {
        "version": VERSION,
        "status": STATUS,
        "canvas_px": CANVAS_PX,
        "title": TITLE,
        "title_rect": TITLE_RECT,
        "cards": _card_placements(selected_size),
        "status_text": MISSING_SKU_STATUS,
        "status_rect": STATUS_RECT,
        "template_sha256": EXPECTED_TEMPLATE_SHA256,
        "seller_articles_displayed": False,
        "wb_articles_displayed": False,
        "barcodes_displayed": False,
        "sku_fallbacks_displayed": False,
        "active_configuration_changed": False,
        "preview_execution_allowed": False,
        "render_execution_allowed": False,
        "fast_workers_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "push_allowed": False,
    }
    provisional = SizeSlideCandidatePlan(
        **values,
        _commitment_sha256="0" * 64,
    )
    return validate_size_slide_followup_plan(
        SizeSlideCandidatePlan(
            **values,
            _commitment_sha256=_commitment(_payload(provisional)),
        )
    )


def validate_size_slide_followup_plan(
    plan: object,
) -> SizeSlideCandidatePlan:
    """Deeply revalidate the fixed candidate and its non-overlapping layout."""

    try:
        valid = (
            type(plan) is SizeSlideCandidatePlan
            and plan.version == VERSION
            and plan.status == STATUS
            and plan.canvas_px == CANVAS_PX
            and plan.title == TITLE
            and plan.title_rect == TITLE_RECT
            and type(plan.cards) is tuple
            and len(plan.cards) == len(CANONICAL_SIZES)
            and tuple(card.size for card in plan.cards) == CANONICAL_SIZES
            and sum(card.selected is True for card in plan.cards) == 1
            and all(type(card) is CardPlacement for card in plan.cards)
            and all(type(card.selected) is bool for card in plan.cards)
            and plan.status_text == MISSING_SKU_STATUS
            and plan.status_rect == STATUS_RECT
            and type(plan.template_sha256) is str
            and _HEX64.fullmatch(plan.template_sha256) is not None
            and plan.template_sha256 == EXPECTED_TEMPLATE_SHA256
            and all(
                getattr(plan, field) is False
                for field in (
                    "seller_articles_displayed",
                    "wb_articles_displayed",
                    "barcodes_displayed",
                    "sku_fallbacks_displayed",
                    "active_configuration_changed",
                    "preview_execution_allowed",
                    "render_execution_allowed",
                    "fast_workers_allowed",
                    "wb_action_allowed",
                    "release_execution_allowed",
                    "push_allowed",
                )
            )
            and all(
                0 <= card.rect[0] < card.rect[2] <= CANVAS_PX[0]
                and 0 <= card.rect[1] < card.rect[3] <= CANVAS_PX[1]
                and not _rectangles_overlap(card.rect, TITLE_RECT)
                and not _rectangles_overlap(card.rect, STATUS_RECT)
                for card in plan.cards
            )
            and all(
                not _rectangles_overlap(first.rect, second.rect)
                for index, first in enumerate(plan.cards)
                for second in plan.cards[index + 1 :]
            )
            and type(plan._commitment_sha256) is str
            and _HEX64.fullmatch(plan._commitment_sha256) is not None
            and plan._commitment_sha256 == _commitment(_payload(plan))
        )
    except Exception:
        valid = False
    if not valid:
        raise SizeSlideCandidateError()
    return plan


def safe_size_slide_followup_summary(plan: object) -> dict[str, object]:
    """Return a path-free summary that cannot activate or execute the candidate."""

    validated = validate_size_slide_followup_plan(plan)
    return {
        "status": validated.status,
        "canvas_px": list(validated.canvas_px),
        "card_count": len(validated.cards),
        "selected_size": next(card.size for card in validated.cards if card.selected),
        "template_sha256": validated.template_sha256,
        "identity_labels_displayed": False,
        "layout_overlap_count": 0,
        "active_configuration_changed": False,
        "preview_execution_allowed": False,
        "render_execution_allowed": False,
        "wb_action_allowed": False,
        "release_execution_allowed": False,
        "push_allowed": False,
    }


def mobile_layout_summary(width: int) -> dict[str, object]:
    """Project candidate regions to one mobile width without pixels or rendering."""

    if type(width) is not int or width not in MOBILE_WIDTHS:
        raise SizeSlideCandidateError()
    height = int(round(PRODUCTION_CANVAS_PX[1] * width / PRODUCTION_CANVAS_PX[0]))
    mobile = (width, height)
    title_rect = _scaled_rect(
        TITLE_SEMANTIC_RECT,
        source=PRODUCTION_CANVAS_PX,
        target=mobile,
    )
    status_rect = _scaled_rect(
        STATUS_SEMANTIC_RECT,
        source=PRODUCTION_CANVAS_PX,
        target=mobile,
    )
    card_zone = _scaled_rect(
        CARD_ZONE,
        source=CANVAS_PX,
        target=mobile,
    )
    if (
        _rectangles_overlap(title_rect, card_zone)
        or _rectangles_overlap(status_rect, card_zone)
        or status_rect[3] > height - 40
    ):
        raise SizeSlideCandidateError()
    return {
        "width": width,
        "height": height,
        "title_rect": list(title_rect),
        "card_zone": list(card_zone),
        "status_rect": list(status_rect),
        "overlap_count": 0,
        "bottom_service_margin_px": height - status_rect[3],
    }
