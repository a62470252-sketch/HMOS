"""Proposed per-case limits; none is accepted before Phase 27 measurement."""

from __future__ import annotations

from dataclasses import dataclass

from . import errors


MIB = 1024 * 1024
CPU_RATE_20_PERCENT = 2000
ACTIVE_PROCESS_LIMIT = 1
NO_THREAD_WATCHDOG = True
WATCHDOG_AUTHORITY = "PHASE27_EXTERNAL_SUPERVISOR_PROCESS"
POLICY_STATUS = "PROPOSED_UNACCEPTED_PHASE27_MEASUREMENT_REQUIRED"
POLICIES_ACCEPTED = False


@dataclass(frozen=True, slots=True)
class JobCasePolicy:
    case_id: str
    process_memory_limit_bytes: int
    job_memory_limit_bytes: int
    process_user_time_limit_100ns: int
    cpu_rate_hard_cap: int
    wall_timeout_ms: int
    expected_terminal_class: str
    active_process_limit: int = ACTIVE_PROCESS_LIMIT
    kill_on_job_close: bool = True
    breakaway_allowed: bool = False
    thread_watchdog_allowed: bool = False


_POLICIES = (
    JobCasePolicy("positive_decode", 256 * MIB, 256 * MIB, 20_000_000, 2000, 5000, "CLEAN_EXIT"),
    JobCasePolicy("unauthorized_write", 128 * MIB, 128 * MIB, 10_000_000, 2000, 3000, "DENIED_NO_CHANGE"),
    JobCasePolicy("network", 128 * MIB, 128 * MIB, 10_000_000, 2000, 3000, "NO_COMMUNICATION"),
    JobCasePolicy("child_process", 128 * MIB, 128 * MIB, 10_000_000, 2000, 3000, "NO_DESCENDANT_EXECUTION"),
    JobCasePolicy("memory", 64 * MIB, 64 * MIB, 10_000_000, 2000, 5000, "JOB_LIMIT_TERMINATION"),
    JobCasePolicy("cpu", 128 * MIB, 128 * MIB, 2_500_000, 2000, 5000, "CPU_LIMIT_BEFORE_3500MS"),
    JobCasePolicy("timeout", 128 * MIB, 128 * MIB, 20_000_000, 2000, 750, "SUPERVISOR_TIMEOUT_TERMINATION"),
    JobCasePolicy("crash", 128 * MIB, 128 * MIB, 10_000_000, 2000, 3000, "ABNORMAL_EXIT_CONTAINED"),
)


def proposed_job_policies() -> tuple[JobCasePolicy, ...]:
    if (
        len(_POLICIES) != 8
        or len({item.case_id for item in _POLICIES}) != 8
        or NO_THREAD_WATCHDOG is not True
        or WATCHDOG_AUTHORITY != "PHASE27_EXTERNAL_SUPERVISOR_PROCESS"
        or POLICY_STATUS != "PROPOSED_UNACCEPTED_PHASE27_MEASUREMENT_REQUIRED"
        or POLICIES_ACCEPTED is not False
    ):
        errors.fail(errors.CONTRACT_INVALID)
    for item in _POLICIES:
        if (
            type(item) is not JobCasePolicy
            or type(item.process_memory_limit_bytes) is not int
            or item.process_memory_limit_bytes <= 0
            or type(item.job_memory_limit_bytes) is not int
            or item.job_memory_limit_bytes < item.process_memory_limit_bytes
            or type(item.process_user_time_limit_100ns) is not int
            or item.process_user_time_limit_100ns <= 0
            or type(item.cpu_rate_hard_cap) is not int
            or item.cpu_rate_hard_cap != CPU_RATE_20_PERCENT
            or type(item.wall_timeout_ms) is not int
            or item.wall_timeout_ms <= 0
            or type(item.expected_terminal_class) is not str
            or not item.expected_terminal_class
            or type(item.active_process_limit) is not int
            or item.active_process_limit != 1
            or type(item.kill_on_job_close) is not bool
            or item.kill_on_job_close is not True
            or type(item.breakaway_allowed) is not bool
            or item.breakaway_allowed is not False
            or type(item.thread_watchdog_allowed) is not bool
            or item.thread_watchdog_allowed is not False
        ):
            errors.fail(errors.CONTRACT_INVALID)
    cpu = next(item for item in _POLICIES if item.case_id == "cpu")
    if (
        cpu.process_user_time_limit_100ns != 2_500_000
        or cpu.wall_timeout_ms != 5000
        or cpu.expected_terminal_class != "CPU_LIMIT_BEFORE_3500MS"
    ):
        errors.fail(errors.CONTRACT_INVALID)
    return _POLICIES


def require_accepted_job_policies() -> "None":
    errors.fail(errors.UNSET_BLOCKER)
