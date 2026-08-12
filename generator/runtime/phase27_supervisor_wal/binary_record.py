"""Bounded fixed-canonical aggregate-record frame parser."""

from __future__ import annotations

from . import errors
from . import wal_contract


MAGIC = b"HM27WR03"
VERSION = 3
DIGEST_BYTES = 32
DIGEST_COUNT = 8
HEADER_BYTES = 36
EXACT_FRAME_BYTES = HEADER_BYTES + DIGEST_BYTES * DIGEST_COUNT
EVENT_IDS = {
    1: "ATTEMPT_OPENED",
    2: "STEP_PREPARED_DURABLE",
    3: "STEP_INTENT_DURABLE",
    4: "STEP_APPLIED_VERIFIED_DURABLE",
    5: "STEP_FAILED",
    6: "SUPERVISOR_DEATH_OBSERVED",
    7: "HELPER_DEATH_OBSERVED",
    8: "RECOVERY_GENERATION_OPENED",
    9: "RECOVERY_PROBE_EFFECT_ABSENT",
    10: "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE",
    11: "RECOVERY_OWNERSHIP_RETAINED",
    12: "CONSTRUCTION_ABANDONED_FOR_CLEANUP",
    13: "ATTEMPT_TERMINAL_SHAPE_REQUESTED",
}
EFFECT_IDS = {
    0: wal_contract.NO_EFFECT,
    **{index: value for index, value in enumerate(wal_contract.CONSTRUCTION_EFFECTS, start=1)},
    **{
        index: value
        for index, value in enumerate(
            wal_contract.cleanup_contract.CLEANUP_EFFECT_CODES,
            start=1 + len(wal_contract.CONSTRUCTION_EFFECTS),
        )
    },
}


def pair_is_canonical(event_id: object, effect_id: object, terminal_flag: object) -> bool:
    if type(event_id) is not int or event_id not in EVENT_IDS:
        return False
    if type(effect_id) is not int or effect_id not in EFFECT_IDS:
        return False
    if type(terminal_flag) is not int or terminal_flag not in {0, 1}:
        return False
    event, effect = EVENT_IDS[event_id], EFFECT_IDS[effect_id]
    if wal_contract.event_effect_compatible(event, effect) is not True:
        return False
    return (event == "ATTEMPT_TERMINAL_SHAPE_REQUESTED") is (terminal_flag == 1)


def parse_fixed_frame(value: object) -> tuple:
    if type(value) is not bytes or len(value) != EXACT_FRAME_BYTES:
        errors.fail(errors.SCHEMA_INVALID)
    if value[:8] != MAGIC or value[8] != VERSION:
        errors.fail(errors.SCHEMA_INVALID)
    event_id, effect_id, terminal_flag = value[9], value[10], value[11]
    if pair_is_canonical(event_id, effect_id, terminal_flag) is not True:
        errors.fail(errors.SCHEMA_INVALID)
    epoch = int.from_bytes(value[12:20], "big", signed=False)
    generation = int.from_bytes(value[20:28], "big", signed=False)
    sequence = int.from_bytes(value[28:36], "big", signed=False)
    if (
        epoch == 0
        or generation == 0
        or generation > wal_contract.MAX_GENERATION
        or sequence == 0
        or sequence > wal_contract.MAX_WAL_RECORDS
    ):
        errors.fail(errors.SCHEMA_INVALID)
    digests = tuple(
        value[HEADER_BYTES + index * DIGEST_BYTES : HEADER_BYTES + (index + 1) * DIGEST_BYTES].hex()
        for index in range(DIGEST_COUNT)
    )
    return (EVENT_IDS[event_id], EFFECT_IDS[effect_id], epoch, generation, sequence) + digests


def encode_fixed_frame(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)
