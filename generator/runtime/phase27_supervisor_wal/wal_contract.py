"""Bounded closed aggregate WAL shape/FSM validation; no trust claim."""

from __future__ import annotations

from . import cleanup_contract
from . import errors
from . import value_safety


WAL_SCHEMA = "hmos.phase27.aggregate-wal.v3"
WAL_VERSION = 3
WAL_DOMAIN = "HMOS_PHASE27_AGGREGATE_WAL_V3"
HASH_ALGORITHM = "SHA-256-NONAUTHENTICATING-CHAIN"
AUTH_ALGORITHM = "HMAC-SHA-256-PROTECTED-KEY-REQUIRED"
AUTHENTICATION_STATUS = "REQUIRED_BUT_UNIMPLEMENTED"
PERSISTENCE_STATUS = "REQUIRED_BUT_UNIMPLEMENTED"
PLAIN_HASH_IS_AUTHENTICATION = False
CRC_IS_AUTHENTICATION = False
COMMITMENTS_CAN_RESTORE_RAW_STATE = False

MAX_WAL_RECORDS = 256
WAL_RECORD_FIXED_ENCODED_BYTES = 640
MAX_WAL_ENCODED_BYTES = MAX_WAL_RECORDS * WAL_RECORD_FIXED_ENCODED_BYTES
MAX_GENERATION = 64

EVENTS = frozenset(
    {
        "ATTEMPT_OPENED",
        "STEP_PREPARED_DURABLE",
        "STEP_INTENT_DURABLE",
        "STEP_APPLIED_VERIFIED_DURABLE",
        "STEP_FAILED",
        "SUPERVISOR_DEATH_OBSERVED",
        "HELPER_DEATH_OBSERVED",
        "RECOVERY_GENERATION_OPENED",
        "RECOVERY_PROBE_EFFECT_ABSENT",
        "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE",
        "RECOVERY_OWNERSHIP_RETAINED",
        "CONSTRUCTION_ABANDONED_FOR_CLEANUP",
        "ATTEMPT_TERMINAL_SHAPE_REQUESTED",
    }
)
CONSTRUCTION_EFFECTS = (
    "CREATE_EXACT_TRANSIENT_PROFILE",
    "APPLY_BUNDLE_RX_ACL",
    "APPLY_PROFILE_REQUIRED_ACL",
    "CREATE_AND_CONFIG_JOB",
    "CREATE_SUSPENDED_HELPER",
    "ASSIGN_HELPER_TO_JOB_BEFORE_RESUME",
    "RESUME_FIXED_SYNTHETIC_HELPER",
)
NO_EFFECT = "NO_EFFECT"
EFFECTS = frozenset((NO_EFFECT,) + CONSTRUCTION_EFFECTS + cleanup_contract.CLEANUP_EFFECT_CODES)
NO_EFFECT_EVENTS = frozenset(
    {
        "ATTEMPT_OPENED",
        "SUPERVISOR_DEATH_OBSERVED",
        "HELPER_DEATH_OBSERVED",
        "RECOVERY_GENERATION_OPENED",
        "RECOVERY_OWNERSHIP_RETAINED",
        "CONSTRUCTION_ABANDONED_FOR_CLEANUP",
        "ATTEMPT_TERMINAL_SHAPE_REQUESTED",
    }
)
WAL_RECORD_FIELD_COUNT = 18


def event_effect_compatible(event: object, effect: object) -> bool:
    if type(event) is not str or event not in EVENTS:
        return False
    if type(effect) is not str or effect not in EFFECTS:
        return False
    if event in NO_EFFECT_EVENTS:
        return effect == NO_EFFECT
    return effect != NO_EFFECT


def _validated_record(value: object) -> tuple:
    record = value_safety.require_exact_tuple(value, WAL_RECORD_FIELD_COUNT)
    (
        schema, version, domain, hash_algorithm, auth_algorithm, epoch, attempt,
        ownership, generation, sequence, event, effect, previous_digest,
        record_digest, previous_auth_tag, auth_tag, payload_commitment,
        terminal_checksum,
    ) = record
    if type(schema) is not str or schema != WAL_SCHEMA:
        errors.fail(errors.SCHEMA_INVALID)
    if type(version) is not int or version != WAL_VERSION:
        errors.fail(errors.SCHEMA_INVALID)
    if type(domain) is not str or domain != WAL_DOMAIN:
        errors.fail(errors.SCHEMA_INVALID)
    if type(hash_algorithm) is not str or hash_algorithm != HASH_ALGORITHM:
        errors.fail(errors.SCHEMA_INVALID)
    if type(auth_algorithm) is not str or auth_algorithm != AUTH_ALGORITHM:
        errors.fail(errors.SCHEMA_INVALID)
    value_safety.require_positive_int(epoch)
    value_safety.require_digest(attempt)
    value_safety.require_digest(ownership)
    value_safety.require_positive_int(generation)
    value_safety.require_positive_int(sequence)
    if generation > MAX_GENERATION or sequence > MAX_WAL_RECORDS:
        errors.fail(errors.SCHEMA_INVALID)
    if event_effect_compatible(event, effect) is not True:
        errors.fail(errors.SCHEMA_INVALID)
    value_safety.require_digest(previous_digest)
    value_safety.require_digest(record_digest)
    value_safety.require_digest(previous_auth_tag)
    value_safety.require_digest(auth_tag)
    value_safety.require_digest(payload_commitment)
    terminal_shape = event == "ATTEMPT_TERMINAL_SHAPE_REQUESTED"
    value_safety.require_terminal_checksum(terminal_checksum, terminal_shape)
    return record


def validate_wal_record(value: object) -> str:
    _validated_record(value)
    return "VALID_UNTRUSTED_UNAUTHENTICATED_RECORD_SHAPE_ONLY"


def validate_wal_chain_shape(
    records: object,
    aggregate_encoded_bytes: object,
    expected_epoch: object,
    expected_attempt_commitment: object,
) -> str:
    if type(records) is not tuple or len(records) == 0:
        errors.fail(errors.CHAIN_INVALID)
    if len(records) > MAX_WAL_RECORDS:
        errors.fail(errors.CHAIN_TOO_LARGE)
    if (
        type(aggregate_encoded_bytes) is not int
        or aggregate_encoded_bytes < len(records) * WAL_RECORD_FIXED_ENCODED_BYTES
        or aggregate_encoded_bytes > MAX_WAL_ENCODED_BYTES
    ):
        errors.fail(errors.CHAIN_TOO_LARGE)
    value_safety.require_positive_int(expected_epoch)
    value_safety.require_digest(expected_attempt_commitment)

    pending_effect: str | None = None
    pending_phase = "NONE"
    construction_index = 0
    construction_abandoned = False
    cleanup_index = 0
    cleanup_started = False
    cleanup_failure_or_unknown = False
    recovery_required = False
    recovery_generation_open = False
    retry_owned = False
    generation = 1
    terminal_shape_seen = False
    prior_digest = value_safety.ZERO_DIGEST
    prior_auth_tag = value_safety.ZERO_DIGEST
    ownership: str | None = None
    seen_digests: set[str] = set()
    seen_tags: set[str] = set()

    for index in range(len(records)):
        record = _validated_record(records[index])
        epoch, attempt, record_ownership = record[5], record[6], record[7]
        record_generation, sequence = record[8], record[9]
        event, effect = record[10], record[11]
        previous_digest, record_digest = record[12], record[13]
        previous_auth_tag, auth_tag = record[14], record[15]

        if terminal_shape_seen is True:
            errors.fail(errors.TRANSITION_INVALID)
        if epoch != expected_epoch or attempt != expected_attempt_commitment:
            errors.fail(errors.CHAIN_INVALID)
        if sequence != index + 1:
            errors.fail(errors.CHAIN_INVALID)
        if previous_digest != prior_digest or previous_auth_tag != prior_auth_tag:
            errors.fail(errors.CHAIN_INVALID)
        if record_digest in seen_digests or auth_tag in seen_tags:
            errors.fail(errors.CHAIN_INVALID)
        if ownership is None:
            ownership = record_ownership
        elif record_ownership != ownership:
            errors.fail(errors.CHAIN_INVALID)

        if index == 0:
            if record_generation != 1 or event != "ATTEMPT_OPENED":
                errors.fail(errors.TRANSITION_INVALID)
        elif event == "RECOVERY_GENERATION_OPENED":
            if (
                recovery_required is not True
                or recovery_generation_open is True
                or record_generation != generation + 1
            ):
                errors.fail(errors.TRANSITION_INVALID)
            generation += 1
            recovery_generation_open = True
            retry_owned = True
        elif record_generation != generation:
            errors.fail(errors.CHAIN_INVALID)
        elif event == "CONSTRUCTION_ABANDONED_FOR_CLEANUP":
            if (
                recovery_generation_open is not True
                or construction_abandoned is True
                or cleanup_started is True
                or construction_index == len(CONSTRUCTION_EFFECTS)
                or pending_phase != "NONE"
            ):
                errors.fail(errors.TRANSITION_INVALID)
            construction_abandoned = True
        elif event == "STEP_PREPARED_DURABLE":
            if pending_phase != "NONE":
                errors.fail(errors.TRANSITION_INVALID)
            if (
                recovery_required is True
                and recovery_generation_open is not True
                and effect not in cleanup_contract.CLEANUP_EFFECT_CODES
            ):
                errors.fail(errors.TRANSITION_INVALID)
            if effect in CONSTRUCTION_EFFECTS:
                if (
                    cleanup_started is True
                    or construction_abandoned is True
                    or construction_index >= len(CONSTRUCTION_EFFECTS)
                    or effect != CONSTRUCTION_EFFECTS[construction_index]
                ):
                    errors.fail(errors.TRANSITION_INVALID)
            else:
                if (
                    construction_index != len(CONSTRUCTION_EFFECTS)
                    and construction_abandoned is not True
                ):
                    errors.fail(errors.TRANSITION_INVALID)
                cleanup_started = True
                if (
                    cleanup_index >= len(cleanup_contract.CLEANUP_EFFECT_CODES)
                    or effect != cleanup_contract.CLEANUP_EFFECT_CODES[cleanup_index]
                ):
                    errors.fail(errors.TRANSITION_INVALID)
            pending_effect = effect
            pending_phase = "PREPARED"
        elif event == "STEP_INTENT_DURABLE":
            if pending_phase != "PREPARED" or effect != pending_effect:
                errors.fail(errors.TRANSITION_INVALID)
            pending_phase = "INTENT"
        elif event in {"STEP_APPLIED_VERIFIED_DURABLE", "STEP_FAILED"}:
            if pending_phase != "INTENT" or effect != pending_effect:
                errors.fail(errors.TRANSITION_INVALID)
            if effect in CONSTRUCTION_EFFECTS:
                if event == "STEP_APPLIED_VERIFIED_DURABLE":
                    construction_index += 1
            else:
                cleanup_index += 1
                if event == "STEP_FAILED":
                    cleanup_failure_or_unknown = True
            if event == "STEP_FAILED":
                recovery_required = True
                recovery_generation_open = False
                retry_owned = True
            pending_effect = None
            pending_phase = "NONE"
        elif event in {"SUPERVISOR_DEATH_OBSERVED", "HELPER_DEATH_OBSERVED"}:
            recovery_required = True
            recovery_generation_open = False
            retry_owned = True
        elif event in {
            "RECOVERY_PROBE_EFFECT_ABSENT",
            "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE",
        }:
            if (
                recovery_generation_open is not True
                or pending_phase == "NONE"
                or effect != pending_effect
                or (
                    event == "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE"
                    and pending_phase != "INTENT"
                )
            ):
                errors.fail(errors.TRANSITION_INVALID)
            if effect in CONSTRUCTION_EFFECTS:
                if (
                    cleanup_started is True
                    or construction_abandoned is True
                    or construction_index >= len(CONSTRUCTION_EFFECTS)
                    or effect != CONSTRUCTION_EFFECTS[construction_index]
                ):
                    errors.fail(errors.TRANSITION_INVALID)
                if event == "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE":
                    construction_index += 1
            else:
                if (
                    cleanup_started is not True
                    or cleanup_index >= len(cleanup_contract.CLEANUP_EFFECT_CODES)
                    or effect != cleanup_contract.CLEANUP_EFFECT_CODES[cleanup_index]
                ):
                    errors.fail(errors.TRANSITION_INVALID)
                if event == "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE":
                    cleanup_index += 1
            pending_effect = None
            pending_phase = "NONE"
        elif event == "RECOVERY_OWNERSHIP_RETAINED":
            if recovery_required is not True:
                errors.fail(errors.TRANSITION_INVALID)
            retry_owned = True
        elif event == "ATTEMPT_TERMINAL_SHAPE_REQUESTED":
            construction_policy_satisfied = (
                construction_index == len(CONSTRUCTION_EFFECTS)
                or construction_abandoned is True
            )
            if (
                construction_policy_satisfied is not True
                or cleanup_started is not True
                or pending_phase != "NONE"
                or cleanup_index != len(cleanup_contract.CLEANUP_EFFECT_CODES)
                or cleanup_failure_or_unknown is True
                or (recovery_required is True and retry_owned is not True)
            ):
                errors.fail(errors.TRANSITION_INVALID)
            terminal_shape_seen = True
        else:
            errors.fail(errors.TRANSITION_INVALID)

        seen_digests.add(record_digest)
        seen_tags.add(auth_tag)
        prior_digest = record_digest
        prior_auth_tag = auth_tag

    return "VALID_UNTRUSTED_UNAUTHENTICATED_CHAIN_SHAPE_ONLY"


def append_and_flush_record(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def authenticate_chain(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def verify_terminal_checksum(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)
