"""External guardian/supervisor/helper role and protocol requirements."""

from __future__ import annotations

from . import errors
from . import value_safety


PROTOCOL_SCHEMA = "hmos.phase27.supervisor-protocol.v2"
PROTOCOL_DOMAIN = "HMOS_PHASE27_SUPERVISOR_PROTOCOL_V2"
SUPERVISOR_KIND = "EXTERNAL_KILLABLE_PROCESS"
HELPER_KIND = "SEPARATE_UNTRUSTED_KILLABLE_PROCESS"
JOB_OWNER = "EXTERNAL_SUPERVISOR_ONLY"
SUPERVISOR_OWNS_EXACTLY_ONE_FINAL_JOB_HANDLE = True
HELPER_MAY_RECEIVE_INHERIT_DUPLICATE_OR_REOPEN_JOB_HANDLE = False
HELPER_MAY_SELF_AUTHORIZE_COMMIT_WAL_OR_CLEANUP = False
HELPER_MAY_SERIALIZE_OR_NAME_AUTHORITY = False
JOB_NOTIFICATION_IS_PROOF = False
PID_ALONE_IS_PROOF = False
EXPLICIT_JOB_ACTIVE_PROCESS_QUERY_WITH_HELD_HANDLE_REQUIRED = True
EXPLICIT_PROCESS_TREE_WAIT_REQUIRED = True
DEATH_LEAVES_ATTEMPT_UNSEALED = True
DEATH_RETAINS_RETRY_OWNERSHIP = True
_DIRECTIONS = frozenset({"SUPERVISOR_TO_HELPER", "HELPER_TO_SUPERVISOR"})
_MESSAGE_TYPES = frozenset(
    {
        "HELPER_READY",
        "BEGIN_FIXED_SYNTHETIC_CASE",
        "FIXED_AGGREGATE_RESULT",
        "FIXED_FAILURE",
        "CANCEL",
        "EXITING",
    }
)
_HELPER_TO_SUPERVISOR_TYPES = frozenset(
    {"HELPER_READY", "FIXED_AGGREGATE_RESULT", "FIXED_FAILURE", "EXITING"}
)
EMPTY_VALUE_SAFE_PAYLOAD = ()
PROTOCOL_FRAME_FIELD_COUNT = 8


def validate_protocol_frame(value: object) -> tuple:
    frame = value_safety.require_exact_tuple(value, PROTOCOL_FRAME_FIELD_COUNT)
    schema, domain, direction, message_type, epoch, attempt, sequence, payload = frame
    if type(schema) is not str or schema != PROTOCOL_SCHEMA:
        errors.fail(errors.SCHEMA_INVALID)
    if type(domain) is not str or domain != PROTOCOL_DOMAIN:
        errors.fail(errors.SCHEMA_INVALID)
    if type(direction) is not str or direction not in _DIRECTIONS:
        errors.fail(errors.SCHEMA_INVALID)
    if type(message_type) is not str or message_type not in _MESSAGE_TYPES:
        errors.fail(errors.SCHEMA_INVALID)
    value_safety.require_positive_int(epoch)
    value_safety.require_digest(attempt)
    value_safety.require_positive_int(sequence)
    if type(payload) is not tuple or len(payload) != 0:
        errors.fail(errors.SCHEMA_INVALID)
    helper_direction = message_type in _HELPER_TO_SUPERVISOR_TYPES
    if helper_direction is True and direction != "HELPER_TO_SUPERVISOR":
        errors.fail(errors.SCHEMA_INVALID)
    if helper_direction is False and direction != "SUPERVISOR_TO_HELPER":
        errors.fail(errors.SCHEMA_INVALID)
    return (
        schema, domain, direction, message_type, epoch, attempt, sequence,
        EMPTY_VALUE_SAFE_PAYLOAD,
    )


def assert_supervisor_invariants() -> str:
    if (
        SUPERVISOR_KIND != "EXTERNAL_KILLABLE_PROCESS"
        or HELPER_KIND != "SEPARATE_UNTRUSTED_KILLABLE_PROCESS"
        or JOB_OWNER != "EXTERNAL_SUPERVISOR_ONLY"
        or SUPERVISOR_OWNS_EXACTLY_ONE_FINAL_JOB_HANDLE is not True
        or HELPER_MAY_RECEIVE_INHERIT_DUPLICATE_OR_REOPEN_JOB_HANDLE is not False
        or HELPER_MAY_SELF_AUTHORIZE_COMMIT_WAL_OR_CLEANUP is not False
        or HELPER_MAY_SERIALIZE_OR_NAME_AUTHORITY is not False
        or JOB_NOTIFICATION_IS_PROOF is not False
        or PID_ALONE_IS_PROOF is not False
        or EXPLICIT_JOB_ACTIVE_PROCESS_QUERY_WITH_HELD_HANDLE_REQUIRED is not True
        or EXPLICIT_PROCESS_TREE_WAIT_REQUIRED is not True
        or DEATH_LEAVES_ATTEMPT_UNSEALED is not True
        or DEATH_RETAINS_RETRY_OWNERSHIP is not True
    ):
        errors.fail(errors.SCHEMA_INVALID)
    return "PASS_SUPERVISOR_ROLE_REQUIREMENTS_PREPARATION_ONLY"


def create_supervisor(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def create_helper(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def create_or_assign_job(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)


def send_protocol_frame(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)
