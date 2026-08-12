"""Deterministic startup/recovery classification without I/O."""

from __future__ import annotations

from . import errors
from . import value_safety


STARTUP_SCHEMA = "hmos.phase27.startup-scan-aggregate.v2"
_CHAIN_STATUSES = frozenset({"VALID_AUTHENTICATED", "BAD_AUTH_OR_CHAIN", "UNKNOWN"})
_VERSION_STATUSES = frozenset({"KNOWN_EXACT", "UNKNOWN"})
_OWNERSHIP_STATUSES = frozenset({"UNAMBIGUOUS", "AMBIGUOUS", "PID_OR_HANDLE_REUSE_RISK"})
_STATE_STATUSES = frozenset({"KNOWN_EXACT", "UNKNOWN"})
NO_ACTIVE = "NO_ACTIVE_ATTEMPT_NEW_ATTEMPT_STILL_REQUIRES_UNLOCK"
RECOVER_ONE = "RECOVER_EXACTLY_ONE_ACTIVE_ATTEMPT_BEFORE_NEW_ATTEMPT"
QUARANTINE = "QUARANTINE_FAIL_CLOSED_NO_MUTATION"
STARTUP_SUMMARY_FIELD_COUNT = 8


def classify_startup_summary(value: object) -> str:
    summary = value_safety.require_exact_tuple(value, STARTUP_SUMMARY_FIELD_COUNT)
    schema, active_count, chain, version, ownership, state, replay, damage = summary
    if type(schema) is not str or schema != STARTUP_SCHEMA:
        return QUARANTINE
    if type(active_count) is not int or active_count < 0 or active_count > 2:
        return QUARANTINE
    if type(chain) is not str or chain not in _CHAIN_STATUSES:
        return QUARANTINE
    if type(version) is not str or version not in _VERSION_STATUSES:
        return QUARANTINE
    if type(ownership) is not str or ownership not in _OWNERSHIP_STATUSES:
        return QUARANTINE
    if type(state) is not str or state not in _STATE_STATUSES:
        return QUARANTINE
    if type(replay) is not bool or type(damage) is not bool:
        return QUARANTINE
    if (
        active_count > 1
        or chain != "VALID_AUTHENTICATED"
        or version != "KNOWN_EXACT"
        or ownership != "UNAMBIGUOUS"
        or state != "KNOWN_EXACT"
        or replay is True
        or damage is True
    ):
        return QUARANTINE
    return RECOVER_ONE if active_count == 1 else NO_ACTIVE


def assert_recovery_completion(
    ordered_steps_attempted: object,
    zero_residuals_verified: object,
    profile_storage_absent_verified: object,
    retry_ownership_released: object,
) -> str:
    values = (
        ordered_steps_attempted,
        zero_residuals_verified,
        profile_storage_absent_verified,
        retry_ownership_released,
    )
    if any(type(item) is not bool for item in values):
        errors.fail(errors.RECOVERY_INCOMPLETE)
    if ordered_steps_attempted is not True:
        errors.fail(errors.RECOVERY_INCOMPLETE)
    if zero_residuals_verified is not True or profile_storage_absent_verified is not True:
        errors.fail(errors.RESIDUAL_STATE_PRESENT)
    if retry_ownership_released is not True:
        errors.fail(errors.RECOVERY_INCOMPLETE)
    return "PASS_RECOVERY_AGGREGATE_REQUIREMENTS_ONLY"


def scan_startup_state(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def recover_active_attempt(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def quarantine_invalid_state(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)
