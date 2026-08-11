"""Mock-exercisable Windows launch state machine; native execution is locked."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import PureWindowsPath
import subprocess
import time

from . import errors
from . import protocol
from . import win32_ctypes as win32
from .builder import PreparedBundle, exact_bundle_path, validate_absolute_windows_path
from .storage import ACL_POLICY_VERSION, ValidatedStoragePolicy


PYTHON_FLAGS = ("-I", "-S", "-B", "-u")
ATTRIBUTE_KEYS = (
    win32.PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
    win32.PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES,
    win32.PROC_THREAD_ATTRIBUTE_CHILD_PROCESS_POLICY,
    win32.PROC_THREAD_ATTRIBUTE_JOB_LIST,
)
PROCESS_MEMORY_LIMIT_BYTES = 256 * 1024 * 1024
JOB_MEMORY_LIMIT_BYTES = 256 * 1024 * 1024
CPU_RATE_HARD_CAP = 2000
PROCESS_USER_TIME_LIMIT_100NS = 20_000_000
PARENT_WALL_TIMEOUT_MS = 5000
MAX_STDERR_BYTES = 512
EXPECTED_CHILD_HANDLE_COUNT = 3
CLEANUP_GRACE_MS = 2000


def _deny_opaque_serialization(*_args: object, **_kwargs: object) -> "None":
    raise TypeError(errors.OPAQUE_SERIALIZATION_DENIED)


class LaunchBlueprint:
    __slots__ = (
        "application_path",
        "worker_path",
        "current_directory",
        "command_argv",
        "command_line",
        "environment",
        "profile_root",
        "profile_temp_root",
        "profile_tmp_root",
        "creation_flags",
        "inherit_handles",
        "attribute_keys",
        "capability_count",
        "loopback_exemption_allowed",
        "child_process_policy",
        "job_limit_flags",
        "active_process_limit",
        "process_memory_limit_bytes",
        "job_memory_limit_bytes",
        "cpu_control_flags",
        "cpu_rate",
        "process_user_time_limit_100ns",
        "parent_wall_timeout_ms",
        "max_stderr_bytes",
        "expected_child_handle_count",
        "job_list_atomic",
        "expected_sys_path",
        "allowed_os_module_roots",
        "architecture_probe_api",
        "required_process_machine",
        "required_native_machine",
        "invocation_moniker",
        "cleanup_capability",
        "real_execution_allowed",
    )

    def __init__(self, **values: object) -> None:
        if set(values) != set(self.__slots__):
            errors.fail(errors.POLICY_INVALID)
        for name in self.__slots__:
            object.__setattr__(self, name, values[name])

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("launch blueprint is immutable")

    __copy__ = _deny_opaque_serialization
    __deepcopy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return (
            "LaunchBlueprint(status='PREPARATION_ONLY', "
            "capability_count=0, job_list_atomic=True, "
            "real_execution_allowed=False)"
        )


@dataclass(frozen=True, slots=True, repr=False)
class NestedJobProbeEvidence:
    parent_membership_queried: bool
    parent_in_job: bool
    active_assignment_probe_required: bool
    active_assignment_probe_performed: bool
    identically_limited_job_used: bool
    probe_process_created_suspended: bool
    probe_primary_thread_never_resumed: bool
    probe_job_terminated: bool
    probe_process_exit_waited: bool
    probe_handles_closed: bool
    compatible: bool
    os_version_only: bool

    def __repr__(self) -> str:
        return "NestedJobProbeEvidence(status='REDACTED')"


@dataclass(frozen=True, slots=True, repr=False)
class AnonymousPipeEvidence:
    child_stdin: int
    child_stdout: int
    child_stderr: int
    parent_stdin: int
    parent_stdout: int
    parent_stderr: int
    all_handles_distinct: bool
    child_ends_inheritable: bool
    parent_ends_inheritable: bool
    anonymous_pipes_only: bool
    inheritable_sentinel_handle: int
    sentinel_inheritable: bool
    sentinel_excluded_from_handle_list: bool
    child_stdin_readable_only: bool
    child_stdout_writable_only: bool
    child_stderr_writable_only: bool
    parent_stdin_writable_only: bool
    parent_stdout_readable_only: bool
    parent_stderr_readable_only: bool
    sentinel_nonfilesystem_nonsocket: bool

    def __repr__(self) -> str:
        return "AnonymousPipeEvidence(status='REDACTED')"


@dataclass(frozen=True, slots=True, repr=False)
class ConfiguredJobEvidence:
    job_handle: int
    extended_limits_set: bool
    cpu_limits_set: bool
    queried_back: bool
    limit_flags: int
    active_process_limit: int
    process_memory_limit_bytes: int
    job_memory_limit_bytes: int
    process_user_time_limit_100ns: int
    cpu_control_flags: int
    cpu_rate: int
    no_breakaway_flags: bool
    job_handle_inheritable: bool

    def __repr__(self) -> str:
        return "ConfiguredJobEvidence(status='REDACTED')"


@dataclass(frozen=True, slots=True, repr=False)
class SuspendedProcessEvidence:
    token_is_appcontainer: bool
    token_appcontainer_sid_equal: bool
    token_capability_group_count: int
    network_isolation_config_queried: bool
    loopback_requeried_after_profile_create: bool
    matching_loopback_exemption_count: int
    process_in_configured_job: bool
    is_process_in_job_queried: bool
    is_process_in_job_same_configured_job_handle: bool
    job_list_applied_at_create: bool
    primary_thread_resume_count: int
    inherited_handle_count: int
    inherited_handles_exact: bool
    child_process_policy_restricted: bool
    unapproved_writable_filesystem_handle_count: int
    process_handle_inheritable: bool
    thread_handle_inheritable: bool
    token_handle_inheritable: bool
    profile_setup_handles_inheritable: bool
    profile_setup_handles_closed_pre_resume: bool
    sentinel_probe_pre_resume: bool
    sentinel_duplicate_from_child_attempted: bool
    sentinel_duplicate_from_child_succeeded: bool
    sentinel_compare_object_handles_used: bool
    sentinel_handle_invalid_in_child: bool
    sentinel_same_object_absent: bool
    is_wow64_process2_queried: bool
    process_machine: int
    native_machine: int
    host_and_child_native_amd64: bool

    def __repr__(self) -> str:
        return "SuspendedProcessEvidence(status='REDACTED')"


@dataclass(frozen=True, slots=True, repr=False)
class ModuleClosureEvidence:
    handshake_process_alive: bool
    enum_process_modules_ex_used: bool
    get_module_filename_ex_w_used: bool
    same_live_process_handle_used_for_module_paths: bool
    module_process_handle_held_through_ack: bool
    all_non_os_modules_under_bundle: bool
    all_os_modules_under_allowed_roots: bool
    sys_path_exact: bool
    user_site_disabled: bool
    site_module_absent: bool
    numpy_origin_under_bundle: bool
    cv2_origin_under_bundle: bool
    base_or_user_site_present: bool
    module_path_value_emitted: bool
    loaded_module_count: int

    def __repr__(self) -> str:
        return "ModuleClosureEvidence(status='REDACTED')"


@dataclass(frozen=True, slots=True)
class MockLaunchResult:
    status: str
    opcode: int
    response_payload_size: int
    decoded_pixels_returned: bool
    real_execution_allowed: bool


class CleanupCapability:
    """Opaque exact cleanup targets captured before any launch-side mutation."""

    __slots__ = (
        "invocation_moniker",
        "profile_root",
        "bundle_root",
        "appcontainer_sid_sha256",
        "profile_restore_descriptor_sha256",
        "bundle_restore_descriptor_sha256",
        "acl_policy_version",
        "exact_created_profile_only",
    )

    def __init__(self, **values: object) -> None:
        if set(values) != set(self.__slots__):
            errors.fail(errors.POLICY_INVALID)
        for name in self.__slots__:
            object.__setattr__(self, name, values[name])

    def __setattr__(self, _name: str, _value: object) -> None:
        raise AttributeError("cleanup capability is immutable")

    __copy__ = _deny_opaque_serialization
    __deepcopy__ = _deny_opaque_serialization
    __reduce__ = _deny_opaque_serialization
    __reduce_ex__ = _deny_opaque_serialization
    __getstate__ = _deny_opaque_serialization

    def __repr__(self) -> str:
        return "CleanupCapability(status='OPAQUE_EXACT_TARGETS')"


def build_launch_blueprint(
    *,
    prepared_bundle: PreparedBundle,
    storage_policy: ValidatedStoragePolicy,
    windows_directory: str,
) -> LaunchBlueprint:
    if type(prepared_bundle) is not PreparedBundle or type(
        storage_policy
    ) is not ValidatedStoragePolicy:
        errors.fail(errors.POLICY_INVALID)
    win32.assert_contract_constants()
    windows_root = validate_absolute_windows_path(windows_directory)
    if storage_policy.bundle_root.casefold() != prepared_bundle.bundle_root.casefold():
        errors.fail(errors.POLICY_INVALID)
    application = validate_absolute_windows_path(prepared_bundle.python_executable)
    worker = validate_absolute_windows_path(prepared_bundle.worker_entrypoint)
    current = validate_absolute_windows_path(prepared_bundle.bundle_root)
    expected_application = exact_bundle_path(current, "python.exe")
    expected_worker = exact_bundle_path(current, "phase25_synthetic_worker.py")
    if application != expected_application or worker != expected_worker:
        errors.fail(errors.POLICY_INVALID)
    argv = (application, *PYTHON_FLAGS, worker)
    command_line = subprocess.list2cmdline(argv)
    environment = (("SystemRoot", windows_root), ("WINDIR", windows_root))
    expected_sys_path = (
        exact_bundle_path(current, "python313.zip"),
        current,
        exact_bundle_path(current, "Lib/site-packages"),
    )
    allowed_os_roots = (
        str(PureWindowsPath(windows_root).joinpath("System32")),
        str(PureWindowsPath(windows_root).joinpath("WinSxS")),
    )
    for value in (*expected_sys_path, *allowed_os_roots):
        validate_absolute_windows_path(value)
    cleanup_capability = CleanupCapability(
        invocation_moniker=storage_policy.invocation_moniker,
        profile_root=storage_policy.profile_root,
        bundle_root=storage_policy.bundle_root,
        appcontainer_sid_sha256=storage_policy.appcontainer_sid_sha256,
        profile_restore_descriptor_sha256=(
            storage_policy.profile_restore_descriptor_sha256
        ),
        bundle_restore_descriptor_sha256=(
            storage_policy.bundle_restore_descriptor_sha256
        ),
        acl_policy_version=storage_policy.acl_policy_version,
        exact_created_profile_only=True,
    )
    return LaunchBlueprint(
        application_path=application,
        worker_path=worker,
        current_directory=current,
        command_argv=argv,
        command_line=command_line,
        environment=environment,
        profile_root=storage_policy.profile_root,
        profile_temp_root=storage_policy.profile_temp_root,
        profile_tmp_root=storage_policy.profile_tmp_root,
        creation_flags=win32.REQUIRED_CREATION_FLAGS,
        inherit_handles=True,
        attribute_keys=ATTRIBUTE_KEYS,
        capability_count=0,
        loopback_exemption_allowed=False,
        child_process_policy=win32.PROCESS_CREATION_CHILD_PROCESS_RESTRICTED,
        job_limit_flags=win32.REQUIRED_JOB_LIMIT_FLAGS,
        active_process_limit=1,
        process_memory_limit_bytes=PROCESS_MEMORY_LIMIT_BYTES,
        job_memory_limit_bytes=JOB_MEMORY_LIMIT_BYTES,
        cpu_control_flags=win32.REQUIRED_CPU_CONTROL_FLAGS,
        cpu_rate=CPU_RATE_HARD_CAP,
        process_user_time_limit_100ns=PROCESS_USER_TIME_LIMIT_100NS,
        parent_wall_timeout_ms=PARENT_WALL_TIMEOUT_MS,
        max_stderr_bytes=MAX_STDERR_BYTES,
        expected_child_handle_count=EXPECTED_CHILD_HANDLE_COUNT,
        job_list_atomic=True,
        expected_sys_path=expected_sys_path,
        allowed_os_module_roots=allowed_os_roots,
        architecture_probe_api="IsWow64Process2",
        required_process_machine=win32.IMAGE_FILE_MACHINE_UNKNOWN,
        required_native_machine=win32.IMAGE_FILE_MACHINE_AMD64,
        invocation_moniker=storage_policy.invocation_moniker,
        cleanup_capability=cleanup_capability,
        real_execution_allowed=False,
    )


def _validate_nested_probe(value: object) -> None:
    if (
        type(value) is not NestedJobProbeEvidence
        or value.parent_membership_queried is not True
        or type(value.parent_in_job) is not bool
        or type(value.active_assignment_probe_required) is not bool
        or type(value.active_assignment_probe_performed) is not bool
        or type(value.identically_limited_job_used) is not bool
        or type(value.probe_process_created_suspended) is not bool
        or type(value.probe_primary_thread_never_resumed) is not bool
        or type(value.probe_job_terminated) is not bool
        or type(value.probe_process_exit_waited) is not bool
        or type(value.probe_handles_closed) is not bool
        or type(value.compatible) is not bool
        or value.compatible is not True
        or value.os_version_only is not False
    ):
        errors.fail(errors.NESTED_JOB_UNPROVEN)
    if value.parent_in_job:
        if (
            value.active_assignment_probe_required is not True
            or value.active_assignment_probe_performed is not True
            or value.identically_limited_job_used is not True
            or value.probe_process_created_suspended is not True
            or value.probe_primary_thread_never_resumed is not True
            or value.probe_job_terminated is not True
            or value.probe_process_exit_waited is not True
            or value.probe_handles_closed is not True
        ):
            errors.fail(errors.NESTED_JOB_UNPROVEN)
    elif (
        value.active_assignment_probe_required is not False
        or value.active_assignment_probe_performed is not False
        or value.identically_limited_job_used is not False
        or value.probe_process_created_suspended is not False
        or value.probe_primary_thread_never_resumed is not False
        or value.probe_job_terminated is not False
        or value.probe_process_exit_waited is not False
        or value.probe_handles_closed is not False
    ):
        errors.fail(errors.NESTED_JOB_UNPROVEN)


def _validate_pipes(value: object) -> AnonymousPipeEvidence:
    if type(value) is not AnonymousPipeEvidence:
        errors.fail(errors.NATIVE_CONTRACT_FAILURE)
    handles = (
        value.child_stdin,
        value.child_stdout,
        value.child_stderr,
        value.parent_stdin,
        value.parent_stdout,
        value.parent_stderr,
    )
    if (
        any(type(handle) is not int or handle <= 0 for handle in handles)
        or len(set(handles)) != 6
        or value.all_handles_distinct is not True
        or value.child_ends_inheritable is not True
        or value.parent_ends_inheritable is not False
        or value.anonymous_pipes_only is not True
        or type(value.inheritable_sentinel_handle) is not int
        or value.inheritable_sentinel_handle <= 0
        or value.inheritable_sentinel_handle in handles
        or value.sentinel_inheritable is not True
        or value.sentinel_excluded_from_handle_list is not True
        or value.child_stdin_readable_only is not True
        or value.child_stdout_writable_only is not True
        or value.child_stderr_writable_only is not True
        or value.parent_stdin_writable_only is not True
        or value.parent_stdout_readable_only is not True
        or value.parent_stderr_readable_only is not True
        or value.sentinel_nonfilesystem_nonsocket is not True
    ):
        errors.fail(errors.NATIVE_CONTRACT_FAILURE)
    return value


def _validate_configured_job(
    value: object, *, blueprint: LaunchBlueprint
) -> ConfiguredJobEvidence:
    if (
        type(value) is not ConfiguredJobEvidence
        or type(value.job_handle) is not int
        or value.job_handle <= 0
        or value.extended_limits_set is not True
        or value.cpu_limits_set is not True
        or value.queried_back is not True
        or type(value.limit_flags) is not int
        or value.limit_flags != blueprint.job_limit_flags
        or value.limit_flags & win32.JOB_OBJECT_FORBIDDEN_BREAKAWAY_FLAGS
        or type(value.active_process_limit) is not int
        or value.active_process_limit != blueprint.active_process_limit
        or type(value.process_memory_limit_bytes) is not int
        or value.process_memory_limit_bytes != blueprint.process_memory_limit_bytes
        or type(value.job_memory_limit_bytes) is not int
        or value.job_memory_limit_bytes != blueprint.job_memory_limit_bytes
        or type(value.process_user_time_limit_100ns) is not int
        or value.process_user_time_limit_100ns
        != blueprint.process_user_time_limit_100ns
        or type(value.cpu_control_flags) is not int
        or value.cpu_control_flags != blueprint.cpu_control_flags
        or type(value.cpu_rate) is not int
        or value.cpu_rate != blueprint.cpu_rate
        or value.no_breakaway_flags is not True
        or value.job_handle_inheritable is not False
    ):
        errors.fail(errors.NATIVE_CONTRACT_FAILURE)
    return value


def _validate_suspended(value: object) -> None:
    if (
        type(value) is not SuspendedProcessEvidence
        or value.token_is_appcontainer is not True
        or value.token_appcontainer_sid_equal is not True
        or type(value.token_capability_group_count) is not int
        or value.token_capability_group_count != 0
        or value.network_isolation_config_queried is not True
        or value.loopback_requeried_after_profile_create is not True
        or type(value.matching_loopback_exemption_count) is not int
        or value.matching_loopback_exemption_count != 0
        or value.process_in_configured_job is not True
        or value.is_process_in_job_queried is not True
        or value.is_process_in_job_same_configured_job_handle is not True
        or value.job_list_applied_at_create is not True
        or type(value.primary_thread_resume_count) is not int
        or value.primary_thread_resume_count != 0
        or type(value.inherited_handle_count) is not int
        or value.inherited_handle_count != EXPECTED_CHILD_HANDLE_COUNT
        or value.inherited_handles_exact is not True
        or value.child_process_policy_restricted is not True
        or type(value.unapproved_writable_filesystem_handle_count) is not int
        or value.unapproved_writable_filesystem_handle_count != 0
        or value.process_handle_inheritable is not False
        or value.thread_handle_inheritable is not False
        or value.token_handle_inheritable is not False
        or value.profile_setup_handles_inheritable is not False
        or value.profile_setup_handles_closed_pre_resume is not True
        or value.sentinel_probe_pre_resume is not True
        or value.sentinel_duplicate_from_child_attempted is not True
        or type(value.sentinel_duplicate_from_child_succeeded) is not bool
        or type(value.sentinel_compare_object_handles_used) is not bool
        or type(value.sentinel_handle_invalid_in_child) is not bool
        or value.sentinel_same_object_absent is not True
        or value.is_wow64_process2_queried is not True
        or type(value.process_machine) is not int
        or value.process_machine != win32.IMAGE_FILE_MACHINE_UNKNOWN
        or type(value.native_machine) is not int
        or value.native_machine != win32.IMAGE_FILE_MACHINE_AMD64
        or value.host_and_child_native_amd64 is not True
    ):
        errors.fail(errors.NATIVE_CONTRACT_FAILURE)
    if value.sentinel_duplicate_from_child_succeeded:
        if (
            value.sentinel_compare_object_handles_used is not True
            or value.sentinel_handle_invalid_in_child is not False
        ):
            errors.fail(errors.NATIVE_CONTRACT_FAILURE)
    elif (
        value.sentinel_compare_object_handles_used is not False
        or value.sentinel_handle_invalid_in_child is not True
    ):
        errors.fail(errors.NATIVE_CONTRACT_FAILURE)


def _validate_module_closure(value: object, *, decode_opcode: bool) -> None:
    if (
        type(value) is not ModuleClosureEvidence
        or value.handshake_process_alive is not True
        or value.enum_process_modules_ex_used is not True
        or value.get_module_filename_ex_w_used is not True
        or value.same_live_process_handle_used_for_module_paths is not True
        or value.module_process_handle_held_through_ack is not True
        or value.all_non_os_modules_under_bundle is not True
        or value.all_os_modules_under_allowed_roots is not True
        or value.sys_path_exact is not True
        or value.user_site_disabled is not True
        or value.site_module_absent is not True
        or value.base_or_user_site_present is not False
        or value.module_path_value_emitted is not False
        or type(value.loaded_module_count) is not int
        or not 1 <= value.loaded_module_count <= 512
        or (decode_opcode and value.numpy_origin_under_bundle is not True)
        or (decode_opcode and value.cv2_origin_under_bundle is not True)
    ):
        errors.fail(errors.NATIVE_CONTRACT_FAILURE)


def _is_sha256(value: object) -> bool:
    return (
        type(value) is str
        and len(value) == 64
        and all(character in "0123456789abcdef" for character in value)
    )


def _validate_cleanup_capability(blueprint: LaunchBlueprint) -> CleanupCapability:
    value = blueprint.cleanup_capability
    if (
        type(value) is not CleanupCapability
        or type(value.invocation_moniker) is not str
        or value.invocation_moniker != blueprint.invocation_moniker
        or validate_absolute_windows_path(value.profile_root) != blueprint.profile_root
        or validate_absolute_windows_path(value.bundle_root)
        != blueprint.current_directory
        or not _is_sha256(value.appcontainer_sid_sha256)
        or not _is_sha256(value.profile_restore_descriptor_sha256)
        or not _is_sha256(value.bundle_restore_descriptor_sha256)
        or type(value.acl_policy_version) is not str
        or value.acl_policy_version != ACL_POLICY_VERSION
        or value.exact_created_profile_only is not True
    ):
        errors.fail(errors.POLICY_INVALID)
    return value


def exercise_mock_launch(
    *, blueprint: LaunchBlueprint, request_frame: bytes, backend: object
) -> MockLaunchResult:
    """Exercise fail-closed ordering against an explicitly synthetic backend."""

    if type(blueprint) is not LaunchBlueprint:
        errors.fail(errors.POLICY_INVALID)
    try:
        if backend.phase25_mock_token() is not _MOCK_BACKEND_TOKEN:
            errors.fail(errors.PREPARATION_ONLY)
    except errors.Phase25SandboxError:
        raise
    except BaseException:
        errors.fail(errors.PREPARATION_ONLY)
    opcode, request_id, request_payload = protocol.decode_request(request_frame)
    cleanup_capability = _validate_cleanup_capability(blueprint)
    deadline_ns = time.monotonic_ns() + blueprint.parent_wall_timeout_ms * 1_000_000

    def require_time() -> int:
        remaining_ns = deadline_ns - time.monotonic_ns()
        if remaining_ns <= 0:
            errors.fail(errors.WALL_TIMEOUT)
        return max(1, (remaining_ns + 999_999) // 1_000_000)

    process_created = False
    result: MockLaunchResult | None = None
    failure_code: str | None = None
    cleanup_failed = False
    run_completed_before_deadline = False
    try:
        _validate_nested_probe(
            backend.probe_nested_job(blueprint, remaining_ms=require_time())
        )
        pipes = _validate_pipes(
            backend.create_anonymous_pipes(remaining_ms=require_time())
        )
        configured_job = _validate_configured_job(
            backend.create_fully_configured_job(
                blueprint, remaining_ms=require_time()
            ),
            blueprint=blueprint,
        )
        backend.create_process_suspended_with_job_list(
            blueprint,
            pipes,
            job_handle=configured_job.job_handle,
            remaining_ms=require_time(),
        )
        process_created = True
        _validate_suspended(
            backend.verify_suspended_process(
                blueprint,
                pipes,
                job_handle=configured_job.job_handle,
                remaining_ms=require_time(),
            )
        )
        previous_suspend_count = backend.resume_primary_thread_once(
            remaining_ms=require_time()
        )
        if type(previous_suspend_count) is not int or previous_suspend_count != 1:
            errors.fail(errors.NATIVE_CONTRACT_FAILURE)
        ready_frame = backend.write_request_and_read_ready(
            request_frame,
            max_frame_bytes=protocol.MAX_FRAME_BYTES,
            remaining_ms=require_time(),
        )
        protocol.decode_ready(
            ready_frame,
            expected_opcode=opcode,
            expected_request_id=request_id,
        )
        _validate_module_closure(
            backend.verify_live_module_closure(
                blueprint, remaining_ms=require_time()
            ),
            decode_opcode=opcode == protocol.OP_SYNTHETIC_PNG_DECODE,
        )
        ack = protocol.encode_ack(opcode, request_id)
        outcome = backend.write_ack_and_finish(
            ack,
            max_response_bytes=protocol.MAX_FRAME_BYTES,
            max_stderr_bytes=blueprint.max_stderr_bytes,
            remaining_ms=require_time(),
        )
        if type(outcome) is not tuple or len(outcome) != 4:
            errors.fail(errors.NATIVE_CONTRACT_FAILURE)
        response, stderr, exit_code, timed_out = outcome
        if timed_out is True:
            errors.fail(errors.WALL_TIMEOUT)
        if (
            timed_out is not False
            or type(stderr) is not bytes
            or stderr != b""
            or type(exit_code) is not int
            or exit_code != 0
        ):
            errors.fail(errors.NATIVE_CONTRACT_FAILURE)
        payload = protocol.decode_response(
            response,
            expected_opcode=opcode,
            expected_request_id=request_id,
            expected_request_payload=request_payload,
        )
        if time.monotonic_ns() > deadline_ns:
            errors.fail(errors.WALL_TIMEOUT)
        run_completed_before_deadline = True
        result = MockLaunchResult(
            status="PASS_SYNTHETIC_MOCK_ONLY",
            opcode=opcode,
            response_payload_size=len(payload),
            decoded_pixels_returned=False,
            real_execution_allowed=False,
        )
    except errors.Phase25SandboxError as caught:
        failure_code = caught.code
    except BaseException:
        failure_code = errors.NATIVE_CONTRACT_FAILURE
    finally:
        cleanup_deadline_ns = time.monotonic_ns() + CLEANUP_GRACE_MS * 1_000_000
        for method_name in (
            "terminate_job_and_wait_child_exit",
            "close_all_handles",
            "remove_invocation_acls_exact",
            "delete_created_profile_exact",
            "verify_profile_storage_absent",
        ):
            try:
                method = getattr(backend, method_name)
                if method(
                    capability=cleanup_capability,
                    deadline_ns=cleanup_deadline_ns,
                ) is not True:
                    cleanup_failed = True
            except BaseException:
                cleanup_failed = True
            try:
                if time.monotonic_ns() > cleanup_deadline_ns:
                    cleanup_failed = True
            except BaseException:
                cleanup_failed = True
        try:
            if time.monotonic_ns() > cleanup_deadline_ns:
                cleanup_failed = True
        except BaseException:
            cleanup_failed = True
    if cleanup_failed:
        errors.fail(errors.RESIDUAL_STATE)
    if failure_code is not None:
        errors.fail(failure_code)
    if (
        result is None
        or process_created is not True
        or run_completed_before_deadline is not True
    ):
        errors.fail(errors.NATIVE_CONTRACT_FAILURE)
    return result


def launch(*_args: object, **_kwargs: object) -> "None":
    """No native backend is present or authorized in this preparation phase."""

    errors.fail(errors.PREPARATION_ONLY)


_MOCK_BACKEND_TOKEN = object()


def _mock_backend_token_for_tests() -> object:
    return _MOCK_BACKEND_TOKEN
