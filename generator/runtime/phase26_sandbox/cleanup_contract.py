"""Declarative crash-safe cleanup order; Phase 27 remains mandatory."""

from __future__ import annotations

from dataclasses import dataclass

from . import errors


SUPERVISOR_KIND = "EXTERNAL_SEPARATE_PROCESS"
THREAD_WATCHDOG_ALLOWED = False
WAL_REQUIRED = True
WAL_ACCEPTED = False
CLEANUP_IMPLEMENTED = False
RETRY_OWNERSHIP_RETAINED_UNTIL_PROFILE_ABSENCE_PROVEN = True


@dataclass(frozen=True, slots=True)
class CleanupStep:
    sequence: int
    code: str
    attempt_even_after_prior_failure: bool


_CLEANUP_ORDER = tuple(
    CleanupStep(sequence, code, True)
    for sequence, code in enumerate(
        (
            "SUPERVISOR_CLOSES_JOB_TO_KILL_TREE",
            "WAIT_FOR_PROCESS_TREE_EXIT",
            "CLOSE_PROCESS_THREAD_PIPE_AND_JOB_HANDLES_ONLY",
            "RESTORE_BUNDLE_DACL_OWNER_AND_GROUP_USING_HELD_TARGET_HANDLES",
            "RESTORE_PROFILE_DACL_OWNER_AND_GROUP_USING_HELD_TARGET_HANDLES",
            "CLOSE_ACL_TREE_ROOT_AND_INSPECTION_HANDLES_AFTER_RESTORE",
            "DELETE_EXACT_NEWLY_CREATED_PROFILE",
            "VERIFY_PROFILE_STORAGE_ABSENT",
            "RECORD_AGGREGATE_CLEANUP_RESULT_AND_SEAL_WAL",
        ),
        start=1,
    )
)

WAL_PREMUTATION_RECORDS = (
    "BATCH_NONCE_COMMITMENT",
    "EXACT_MONIKER_COMMITMENT",
    "PREEXISTENCE_ABSENCE_PROOF",
    "PROFILE_SID_COMMITMENT",
    "BUNDLE_RESTORE_DESCRIPTOR_COMMITMENT",
    "PROFILE_RESTORE_DESCRIPTOR_COMMITMENT",
    "ORDERED_MUTATION_CHECKPOINTS",
    "SUPERVISOR_OWNED_JOB_HANDLE_CHECKPOINT",
)


def cleanup_order() -> tuple[CleanupStep, ...]:
    if (
        SUPERVISOR_KIND != "EXTERNAL_SEPARATE_PROCESS"
        or THREAD_WATCHDOG_ALLOWED is not False
        or WAL_REQUIRED is not True
        or WAL_ACCEPTED is not False
        or CLEANUP_IMPLEMENTED is not False
        or RETRY_OWNERSHIP_RETAINED_UNTIL_PROFILE_ABSENCE_PROVEN is not True
        or tuple(step.sequence for step in _CLEANUP_ORDER) != tuple(range(1, 10))
        or any(step.attempt_even_after_prior_failure is not True for step in _CLEANUP_ORDER)
    ):
        errors.fail(errors.CONTRACT_INVALID)
    return _CLEANUP_ORDER


def require_phase27_supervisor_wal() -> "None":
    errors.fail(errors.UNSET_BLOCKER)
