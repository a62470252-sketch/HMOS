"""Pure, non-executable source-preparation stages for the accepted 15 artworks."""

from __future__ import annotations

from dataclasses import asdict, dataclass


VERSION = "1.0"
STAGE_SOURCE_PREP_1 = "SOURCE_PREP_1"
STAGE_PROFILE_PREP_5 = "PROFILE_PREP_5"
STAGE_MATRIX_PREP_15 = "MATRIX_PREP_15"

PILOT_ARTWORK_IDS = ("1042",)
URBAN_PROFILE_ARTWORK_IDS = ("1048", "1042", "1047", "1050", "1043")
MATRIX_ARTWORK_IDS = (
    "518",
    "510",
    "525",
    "512",
    "966",
    "1101",
    "2008",
    "1136",
    "396",
    "598",
    "1048",
    "1042",
    "1047",
    "1050",
    "1043",
)

_ARTWORK_IDS_BY_STAGE = {
    STAGE_SOURCE_PREP_1: PILOT_ARTWORK_IDS,
    STAGE_PROFILE_PREP_5: URBAN_PROFILE_ARTWORK_IDS,
    STAGE_MATRIX_PREP_15: MATRIX_ARTWORK_IDS,
}


class BatchPreparationStageError(ValueError):
    """Fixed, value-free failure at the pure preparation-stage boundary."""


@dataclass(frozen=True, slots=True)
class BatchPreparationStage:
    version: str
    stage: str
    artwork_ids: tuple[str, ...]
    artwork_count: int
    size_record_count: int
    media_master_asset_count: int
    sku_package_count: int
    sku_package_card_count: int
    source_preflight_required: bool
    routing_preflight_required: bool
    composed_visual_qa_required: bool
    preview_execution_allowed: bool
    wb_action_allowed: bool
    release_allowed: bool
    push_allowed: bool

    def to_dict(self) -> dict[str, object]:
        return asdict(self)


def plan_batch_preparation_stage(stage: str) -> BatchPreparationStage:
    if type(stage) is not str or stage not in _ARTWORK_IDS_BY_STAGE:
        raise BatchPreparationStageError("BPS001_STAGE_INVALID")
    artwork_ids = _ARTWORK_IDS_BY_STAGE[stage]
    artwork_count = len(artwork_ids)
    return BatchPreparationStage(
        version=VERSION,
        stage=stage,
        artwork_ids=artwork_ids,
        artwork_count=artwork_count,
        size_record_count=artwork_count * 6,
        media_master_asset_count=artwork_count * 16,
        sku_package_count=artwork_count * 6,
        sku_package_card_count=artwork_count * 6 * 11,
        source_preflight_required=True,
        routing_preflight_required=True,
        composed_visual_qa_required=True,
        preview_execution_allowed=False,
        wb_action_allowed=False,
        release_allowed=False,
        push_allowed=False,
    )


def preparation_stage_chain() -> tuple[BatchPreparationStage, ...]:
    return tuple(
        plan_batch_preparation_stage(stage)
        for stage in (
            STAGE_SOURCE_PREP_1,
            STAGE_PROFILE_PREP_5,
            STAGE_MATRIX_PREP_15,
        )
    )
