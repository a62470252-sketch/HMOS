"""Exact aggregate residual classes required before future trusted seal."""

from __future__ import annotations

from . import errors


RESIDUAL_CLASSES = (
    "ACTIVE_JOB_PROCESSES_OR_DESCENDANTS",
    "PROCESS_THREAD_PIPE_OR_JOB_HANDLES",
    "BUNDLE_DESCRIPTOR_OR_IDENTITY_DRIFT",
    "PROFILE_DESCRIPTOR_OR_IDENTITY_DRIFT",
    "INSPECTION_HANDLES",
    "CREATED_PROFILE_OR_PROFILE_STORAGE",
    "LOOPBACK_EXEMPTION_OR_CONFIG",
    "UNEXPECTED_TEMP_CACHE_DUMP_OR_OUTPUT",
    "ACTIVE_RECOVERY_VAULT_OR_PLAINTEXT",
)
API_SUCCESS_ALONE_IS_PROOF = False
UNKNOWN_RESIDUAL_ALLOWS_SEAL = False


def validate_zero_residual_counts(value: object) -> str:
    counts = value if type(value) is tuple and len(value) == len(RESIDUAL_CLASSES) else None
    if counts is None:
        errors.fail(errors.SCHEMA_INVALID)
    for item in counts:
        if type(item) is not int or item != 0:
            errors.fail(errors.RESIDUAL_STATE_PRESENT)
    return "PASS_ZERO_RESIDUAL_AGGREGATE_SHAPE_ONLY"


def inspect_residuals(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)
