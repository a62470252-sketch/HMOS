"""Restart identity and manual-quarantine requirements only."""

from __future__ import annotations

from . import errors


RESTART_LOSES_HELD_HANDLES = True
PATH_ALONE_SUFFICIENT = False
REPLACEMENT_MUTATION_ALLOWED = False
PREEXISTING_OR_OTHER_ATTEMPT_PROFILE_DELETION_ALLOWED = False
MANUAL_QUARANTINE_REASONS = (
    "CHANGED_MISSING_OR_REPLACED_IDENTITY",
    "UNAVAILABLE_RAW_BEFORE_IMAGE",
    "UNVERIFIABLE_CURRENT_STATE",
    "REPARSE_OR_CONTAINMENT_AMBIGUITY",
    "VOLUME_OR_FILE_IDENTITY_MISMATCH_OR_REUSE",
    "PROFILE_PREEXISTED_OR_OTHER_ATTEMPT_OWNED",
    "DESCRIPTOR_CHANGED_AFTER_CAPTURE",
    "REPEATED_UNCERTAIN_MUTATION_RISK",
)


def classify_reopen_proof(value: object) -> str:
    proof = value if type(value) is tuple and len(value) == 7 else None
    if proof is None or any(type(item) is not bool for item in proof):
        errors.fail(errors.SCHEMA_INVALID)
    if all(item is True for item in proof):
        return "EXACT_IDENTITY_REOPEN_REQUIREMENTS_PRESENT"
    return "MANUAL_QUARANTINE_UNSEALED_DO_NOT_MUTATE"


def reopen_target(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)
