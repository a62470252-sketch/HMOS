"""Normal cleanup order and separate emergency death containment."""

from __future__ import annotations

from . import errors


THREAD_WATCHDOG_ALLOWED = False
EXTERNAL_SUPERVISOR_REQUIRED = True
ATTEMPT_ALL_AFTER_FAILURE_REQUIRED = True
ZERO_RESIDUAL_PROOF_REQUIRED_FOR_SEAL = True
NORMAL_CLEANUP_USES_KILL_ON_LAST_HANDLE_CLOSE_AS_PROOF = False
SUPERVISOR_DEATH_EMERGENCY_LAST_HANDLE_CLOSE_CONTAINMENT = True

CLEANUP_STEPS = (
    (1, "REQUEST_TERMINATE_JOB_TREE_RETAIN_EXCLUSIVE_JOB_HANDLE", True, True, 1),
    (2, "QUERY_JOB_ACTIVE_PROCESS_ZERO_AND_WAIT_TREE_EXIT_USING_HELD_JOB_HANDLE", True, True, 1),
    (3, "CLOSE_PROCESS_THREAD_PIPE_AND_EXCLUSIVE_JOB_HANDLES", True, True, 0),
    (4, "RESTORE_BUNDLE_DACL_OWNER_GROUP_USING_HELD_TARGET_HANDLES", True, True, 0),
    (5, "RESTORE_PROFILE_DACL_OWNER_GROUP_USING_HELD_TARGET_HANDLES", True, True, 0),
    (6, "CLOSE_ACL_TREE_ROOT_AND_INSPECTION_HANDLES_AFTER_RESTORE", True, True, 0),
    (7, "DELETE_EXACT_NEWLY_CREATED_PROFILE", True, True, 0),
    (8, "VERIFY_PROFILE_STORAGE_ABSENT", True, True, 0),
    (9, "VERIFY_EVERY_RESIDUAL_CLASS_ZERO_THEN_REQUEST_SEAL", True, True, 0),
)
CLEANUP_EFFECT_CODES = tuple(item[1] for item in CLEANUP_STEPS)


def cleanup_steps() -> tuple[tuple[int, str, bool, bool, int], ...]:
    expected_job_counts = (1, 1, 0, 0, 0, 0, 0, 0, 0)
    if (
        THREAD_WATCHDOG_ALLOWED is not False
        or EXTERNAL_SUPERVISOR_REQUIRED is not True
        or ATTEMPT_ALL_AFTER_FAILURE_REQUIRED is not True
        or ZERO_RESIDUAL_PROOF_REQUIRED_FOR_SEAL is not True
        or NORMAL_CLEANUP_USES_KILL_ON_LAST_HANDLE_CLOSE_AS_PROOF is not False
        or SUPERVISOR_DEATH_EMERGENCY_LAST_HANDLE_CLOSE_CONTAINMENT is not True
        or tuple(item[0] for item in CLEANUP_STEPS) != tuple(range(1, 10))
        or tuple(item[4] for item in CLEANUP_STEPS) != expected_job_counts
        or any(type(item) is not tuple or len(item) != 5 for item in CLEANUP_STEPS)
        or any(item[2] is not True or item[3] is not True for item in CLEANUP_STEPS)
    ):
        errors.fail(errors.SCHEMA_INVALID)
    return CLEANUP_STEPS


def execute_cleanup(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def emergency_close_last_job_handle(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def seal_after_cleanup(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)
