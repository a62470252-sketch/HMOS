from __future__ import annotations

from pathlib import Path, PureWindowsPath
import sys
import unittest
from unittest import mock


GENERATOR_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERATOR_ROOT / "runtime"))

from phase25_sandbox import builder, errors, launcher, protocol, storage  # noqa: E402
from phase25_sandbox import trusted_pins, win32_ctypes as win32  # noqa: E402


def _prepared_bundle() -> builder.PreparedBundle:
    root = str(
        PureWindowsPath(r"C:\LocalAppData").joinpath(trusted_pins.BUNDLE_RELATIVE_ID)
    )
    return builder.PreparedBundle(
        manifest_sha256="1" * 64,
        bundle_tree_sha256="2" * 64,
        bundle_root=root,
        python_executable=builder.exact_bundle_path(root, "python.exe"),
        worker_entrypoint=builder.exact_bundle_path(
            root, "phase25_synthetic_worker.py"
        ),
        appcontainer_moniker=trusted_pins.APPCONTAINER_MONIKER,
        file_count=12,
        directory_count=5,
        exact_paths_verified=True,
        non_reparse_verified=True,
        external_manifest_verified=True,
        real_execution_allowed=False,
    )


def _storage_evidence(
    prepared: builder.PreparedBundle, **changes: object
) -> storage.StorageIsolationEvidence:
    profile = r"C:\LocalAppData\Packages\SyntheticProfile\AC"
    values: dict[str, object] = {
        "invocation_moniker": trusted_pins.APPCONTAINER_MONIKER,
        "profile_root": profile,
        "profile_temp_root": profile + r"\Temp",
        "profile_tmp_root": profile + r"\Temp",
        "bundle_root": prepared.bundle_root,
        "profile_created_for_invocation": True,
        "profile_preexisted": False,
        "preexisting_profile_absence_queried_by_exact_moniker": True,
        "profile_root_non_reparse": True,
        "temp_root_non_reparse": True,
        "bundle_root_non_reparse": True,
        "profile_inheritable_deny_write_acl": True,
        "profile_acl_protected": True,
        "profile_deny_write_mask": storage.FILESYSTEM_DENY_WRITE_MASK,
        "profile_deny_ace_exact_sid": True,
        "profile_deny_ace_object_container_inherit": True,
        "bundle_sid_rx_only_acl": True,
        "bundle_acl_protected": True,
        "bundle_allow_read_execute_mask": storage.BUNDLE_ALLOW_READ_EXECUTE_MASK,
        "bundle_allow_ace_exact_sid": True,
        "bundle_allow_ace_object_container_inherit": True,
        "bundle_write_ace_absent": True,
        "profile_owner_control_preserved": True,
        "bundle_owner_control_preserved": True,
        "host_system_full_control_preserved": True,
        "restore_descriptor_captured": True,
        "acl_policy_version": storage.ACL_POLICY_VERSION,
        "profile_security_descriptor_sha256": "3" * 64,
        "bundle_security_descriptor_sha256": "4" * 64,
        "profile_restore_descriptor_sha256": "5" * 64,
        "bundle_restore_descriptor_sha256": "6" * 64,
        "appcontainer_sid_sha256": "7" * 64,
        "security_descriptor_hashes_recomputed": True,
        "profile_folder_path_from_api": True,
        "profile_folder_sid_equal": True,
        "child_temp_resolution_verified": True,
        "child_tmp_resolution_verified": True,
        "profile_bundle_disjoint": True,
        "profile_root_write_denied": True,
        "profile_temp_write_denied": True,
        "bundle_root_write_denied": True,
        "bundle_child_write_denied": True,
        "probe_used_exact_appcontainer_token": True,
        "unapproved_writable_filesystem_handle_count": 0,
        "acl_identity_stable": True,
        "cleanup_scope_exact_created_profile": True,
        "delete_profile_after_batch_required": True,
    }
    values.update(changes)
    return storage.StorageIsolationEvidence(**values)


def _blueprint() -> tuple[launcher.LaunchBlueprint, storage.ValidatedStoragePolicy]:
    prepared = _prepared_bundle()
    policy = storage.validate_storage_isolation(
        _storage_evidence(prepared), prepared_bundle=prepared
    )
    return (
        launcher.build_launch_blueprint(
            prepared_bundle=prepared,
            storage_policy=policy,
            windows_directory=r"C:\Windows",
        ),
        policy,
    )


class _MutableClock:
    def __init__(self) -> None:
        self.now = 0

    def __call__(self) -> int:
        return self.now


class _Backend:
    def __init__(
        self, defect: str | None = None, *, clock: _MutableClock | None = None
    ) -> None:
        self.defect = defect
        self.clock = clock
        self.events: list[str] = []
        self.request_id = 77
        self.job_handle_at_create: int | None = None
        self.job_handle_at_verify: int | None = None
        self.cleanup_capabilities: list[launcher.CleanupCapability] = []

    def phase25_mock_token(self):
        return launcher._mock_backend_token_for_tests()

    def probe_nested_job(self, _blueprint, *, remaining_ms: int):
        self.events.append("probe_nested")
        if self.defect == "parent_not_in_job":
            return launcher.NestedJobProbeEvidence(
                parent_membership_queried=True,
                parent_in_job=False,
                active_assignment_probe_required=False,
                active_assignment_probe_performed=False,
                identically_limited_job_used=False,
                probe_process_created_suspended=False,
                probe_primary_thread_never_resumed=False,
                probe_job_terminated=False,
                probe_process_exit_waited=False,
                probe_handles_closed=False,
                compatible=True,
                os_version_only=False,
            )
        return launcher.NestedJobProbeEvidence(
            parent_membership_queried=True,
            parent_in_job=True,
            active_assignment_probe_required=True,
            active_assignment_probe_performed=True,
            identically_limited_job_used=True,
            probe_process_created_suspended=self.defect != "probe_not_suspended",
            probe_primary_thread_never_resumed=self.defect != "probe_resumed",
            probe_job_terminated=self.defect != "probe_not_terminated",
            probe_process_exit_waited=self.defect != "probe_not_waited",
            probe_handles_closed=self.defect != "probe_not_closed",
            compatible=self.defect != "nested",
            os_version_only=False,
        )

    def create_anonymous_pipes(self, *, remaining_ms: int):
        self.events.append("pipes")
        if self.defect == "pipes_created_then_raise":
            raise RuntimeError("fixed mock failure")
        return launcher.AnonymousPipeEvidence(
            11,
            12,
            13,
            14,
            15,
            16,
            True,
            True,
            False,
            True,
            99,
            True,
            True,
            self.defect != "pipe_direction",
            True,
            True,
            True,
            True,
            True,
            True,
        )

    def create_fully_configured_job(self, _blueprint, *, remaining_ms: int):
        self.events.append("job")
        if self.defect == "job_created_then_raise":
            raise RuntimeError("fixed mock failure")
        return launcher.ConfiguredJobEvidence(
            101,
            True,
            True,
            True,
            _blueprint.job_limit_flags,
            _blueprint.active_process_limit,
            _blueprint.process_memory_limit_bytes,
            _blueprint.job_memory_limit_bytes,
            _blueprint.process_user_time_limit_100ns,
            _blueprint.cpu_control_flags,
            1999 if self.defect == "job_query" else _blueprint.cpu_rate,
            True,
            self.defect == "job_inheritable",
        )

    def create_process_suspended_with_job_list(
        self, _blueprint, _pipes, *, job_handle: int, remaining_ms: int
    ):
        self.events.append("create_suspended_job_list")
        self.job_handle_at_create = job_handle
        if self.defect == "process_created_then_raise":
            raise RuntimeError("fixed mock failure")

    def verify_suspended_process(
        self, _blueprint, _pipes, *, job_handle: int, remaining_ms: int
    ):
        self.events.append("verify_suspended")
        self.job_handle_at_verify = job_handle
        return launcher.SuspendedProcessEvidence(
            token_is_appcontainer=self.defect != "token",
            token_appcontainer_sid_equal=True,
            token_capability_group_count=0,
            network_isolation_config_queried=True,
            loopback_requeried_after_profile_create=True,
            matching_loopback_exemption_count=(
                1 if self.defect == "loopback" else 0
            ),
            process_in_configured_job=True,
            is_process_in_job_queried=True,
            is_process_in_job_same_configured_job_handle=(
                self.defect != "job_handle_mismatch"
            ),
            job_list_applied_at_create=True,
            primary_thread_resume_count=0,
            inherited_handle_count=3,
            inherited_handles_exact=True,
            child_process_policy_restricted=True,
            unapproved_writable_filesystem_handle_count=0,
            process_handle_inheritable=self.defect == "process_handle_inheritable",
            thread_handle_inheritable=False,
            token_handle_inheritable=False,
            profile_setup_handles_inheritable=False,
            profile_setup_handles_closed_pre_resume=True,
            sentinel_probe_pre_resume=True,
            sentinel_duplicate_from_child_attempted=True,
            sentinel_duplicate_from_child_succeeded=(
                self.defect == "sentinel_reused_other_object"
            ),
            sentinel_compare_object_handles_used=(
                self.defect == "sentinel_reused_other_object"
            ),
            sentinel_handle_invalid_in_child=(
                self.defect != "sentinel_reused_other_object"
            ),
            sentinel_same_object_absent=self.defect != "sentinel",
            is_wow64_process2_queried=True,
            process_machine=(
                0x014C if self.defect == "wow64" else win32.IMAGE_FILE_MACHINE_UNKNOWN
            ),
            native_machine=win32.IMAGE_FILE_MACHINE_AMD64,
            host_and_child_native_amd64=self.defect != "wow64",
        )

    def resume_primary_thread_once(self, *, remaining_ms: int):
        self.events.append("resume_once")
        return 0 if self.defect == "resume" else 1

    def write_request_and_read_ready(
        self, request: bytes, *, max_frame_bytes: int, remaining_ms: int
    ) -> bytes:
        self.events.append("ready")
        opcode, request_id, _payload = protocol.decode_request(request)
        self.request_id = request_id
        return protocol.encode_ready(opcode, request_id)

    def verify_live_module_closure(self, _blueprint, *, remaining_ms: int):
        self.events.append("module_closure")
        return launcher.ModuleClosureEvidence(
            True,
            True,
            True,
            self.defect != "module_handle",
            True,
            self.defect != "host_site",
            True,
            True,
            True,
            True,
            True,
            True,
            self.defect == "host_site",
            False,
            42,
        )

    def write_ack_and_finish(
        self,
        ack: bytes,
        *,
        max_response_bytes: int,
        max_stderr_bytes: int,
        remaining_ms: int,
    ):
        self.events.append("finish")
        if self.defect == "cleanup_after_run_deadline" and self.clock is not None:
            self.clock.now = 4_999_000_000
        protocol.decode_ack(
            ack,
            expected_opcode=protocol.OP_SYNTHETIC_PNG_DECODE,
            expected_request_id=self.request_id,
        )
        response = protocol.encode_response(
            opcode=protocol.OP_SYNTHETIC_PNG_DECODE,
            request_id=self.request_id,
            status=protocol.STATUS_OK,
            payload=protocol.EXPECTED_DECODE_DESCRIPTOR,
        )
        if self.defect == "timeout":
            return response, b"", 0, True
        if self.defect == "crash":
            return response, b"FIXED", 3, False
        return response, b"", 0, False

    def _record_cleanup_capability(
        self, capability: launcher.CleanupCapability
    ) -> None:
        self.cleanup_capabilities.append(capability)

    def terminate_job_and_wait_child_exit(
        self, *, capability: launcher.CleanupCapability, deadline_ns: int
    ):
        self.events.append("cleanup_terminate_wait")
        self._record_cleanup_capability(capability)
        if self.clock is not None and self.defect == "cleanup_after_run_deadline":
            self.clock.now = 6_000_000_000
        if self.clock is not None and self.defect == "cleanup_overrun":
            self.clock.now = deadline_ns + 1
        return self.defect != "cleanup_kill"

    def close_all_handles(
        self, *, capability: launcher.CleanupCapability, deadline_ns: int
    ):
        self.events.append("cleanup_close_handles")
        self._record_cleanup_capability(capability)
        return self.defect != "cleanup_close"

    def remove_invocation_acls_exact(
        self, *, capability: launcher.CleanupCapability, deadline_ns: int
    ):
        self.events.append("cleanup_remove_acls")
        self._record_cleanup_capability(capability)
        return self.defect != "cleanup_acl"

    def delete_created_profile_exact(
        self, *, capability: launcher.CleanupCapability, deadline_ns: int
    ):
        self.events.append("cleanup_delete_profile")
        self._record_cleanup_capability(capability)
        return self.defect != "cleanup_profile"

    def verify_profile_storage_absent(
        self, *, capability: launcher.CleanupCapability, deadline_ns: int
    ):
        self.events.append("cleanup_verify_absent")
        self._record_cleanup_capability(capability)
        return self.defect != "cleanup_residual"


class LauncherTests(unittest.TestCase):
    def setUp(self) -> None:
        self.blueprint, self.storage_policy = _blueprint()
        self.request = protocol.encode_request(
            protocol.OP_SYNTHETIC_PNG_DECODE,
            77,
            protocol.SYNTHETIC_PNG_BYTES,
        )

    def test_blueprint_has_exact_zero_capability_atomic_job_policy(self) -> None:
        plan = self.blueprint
        self.assertEqual(plan.capability_count, 0)
        self.assertFalse(plan.loopback_exemption_allowed)
        self.assertEqual(
            plan.attribute_keys,
            (
                0x00020002,
                0x00020009,
                0x0002000E,
                0x0002000D,
            ),
        )
        self.assertTrue(plan.job_list_atomic)
        self.assertEqual(plan.creation_flags, 0x08080404)
        self.assertEqual(plan.active_process_limit, 1)
        self.assertEqual(plan.job_limit_flags & 0x1800, 0)
        self.assertEqual(plan.cpu_control_flags, 5)
        self.assertEqual(plan.expected_child_handle_count, 3)
        self.assertEqual(plan.command_argv[1:5], ("-I", "-S", "-B", "-u"))
        self.assertNotIn("CREATE_BREAKAWAY_FROM_JOB", plan.command_line)
        self.assertEqual(plan.architecture_probe_api, "IsWow64Process2")
        self.assertEqual(plan.required_process_machine, 0)
        self.assertEqual(plan.required_native_machine, 0x8664)

    def test_environment_is_exact_and_host_site_injection_is_absent(self) -> None:
        names = tuple(name for name, _value in self.blueprint.environment)
        self.assertEqual(names, ("SystemRoot", "WINDIR"))
        self.assertTrue(
            {
                "PATH",
                "PYTHONPATH",
                "PYTHONHOME",
                "USERPROFILE",
                "APPDATA",
                "LOCALAPPDATA",
                "TEMP",
                "TMP",
            }.isdisjoint(names)
        )
        self.assertEqual(self.blueprint.expected_sys_path[1], self.blueprint.current_directory)

    def test_storage_contract_proves_bundle_profile_and_temp_write_denial(self) -> None:
        self.assertTrue(self.storage_policy.bundle_rx_only)
        self.assertTrue(self.storage_policy.profile_write_denied)
        self.assertTrue(self.storage_policy.temp_write_denied)
        self.assertEqual(
            self.storage_policy.registry_isolation_status,
            storage.REGISTRY_ISOLATION_STATUS,
        )
        prepared = _prepared_bundle()
        for field in (
            "bundle_root_write_denied",
            "profile_root_write_denied",
            "profile_temp_write_denied",
        ):
            with self.subTest(field=field):
                with self.assertRaises(errors.Phase25SandboxError):
                    storage.validate_storage_isolation(
                        _storage_evidence(prepared, **{field: False}),
                        prepared_bundle=prepared,
                    )

    def test_storage_paths_reject_equality_both_overlap_directions_and_temp_alias(self) -> None:
        prepared = _prepared_bundle()
        cases = (
            {
                "profile_root": prepared.bundle_root,
                "profile_temp_root": prepared.bundle_root + r"\Temp",
                "profile_tmp_root": prepared.bundle_root + r"\Temp",
            },
            {
                "profile_root": r"C:\LocalAppData",
                "profile_temp_root": r"C:\LocalAppData\Temp",
                "profile_tmp_root": r"C:\LocalAppData\Temp",
            },
            {
                "profile_root": prepared.bundle_root + r"\Profile",
                "profile_temp_root": prepared.bundle_root + r"\Profile\Temp",
                "profile_tmp_root": prepared.bundle_root + r"\Profile\Temp",
            },
            {
                "profile_temp_root": r"C:\LocalAppData\Packages\SyntheticProfile\AC\Other\Temp",
                "profile_tmp_root": r"C:\LocalAppData\Packages\SyntheticProfile\AC\Other\Temp",
            },
        )
        for changes in cases:
            with self.subTest(changes=tuple(changes)):
                with self.assertRaises(errors.Phase25SandboxError):
                    storage.validate_storage_isolation(
                        _storage_evidence(prepared, **changes),
                        prepared_bundle=prepared,
                    )

    def test_mock_launch_passes_and_cleanup_precedes_pass(self) -> None:
        backend = _Backend()
        result = launcher.exercise_mock_launch(
            blueprint=self.blueprint,
            request_frame=self.request,
            backend=backend,
        )
        self.assertEqual(result.status, "PASS_SYNTHETIC_MOCK_ONLY")
        self.assertFalse(result.decoded_pixels_returned)
        self.assertFalse(result.real_execution_allowed)
        self.assertEqual(
            backend.events[-5:],
            [
                "cleanup_terminate_wait",
                "cleanup_close_handles",
                "cleanup_remove_acls",
                "cleanup_delete_profile",
                "cleanup_verify_absent",
            ],
        )
        self.assertLess(
            backend.events.index("create_suspended_job_list"),
            backend.events.index("resume_once"),
        )
        self.assertEqual(backend.job_handle_at_create, 101)
        self.assertEqual(backend.job_handle_at_verify, 101)
        self.assertLess(backend.events.index("module_closure"), backend.events.index("finish"))
        self.assertEqual(len(backend.cleanup_capabilities), 5)
        self.assertTrue(
            all(
                capability is self.blueprint.cleanup_capability
                for capability in backend.cleanup_capabilities
            )
        )
        self.assertNotIn(r"C:\LocalAppData", repr(self.blueprint.cleanup_capability))
        with self.assertRaises(AttributeError):
            self.blueprint.cleanup_capability.profile_root = r"C:\forged"

    def test_mocked_launch_contract_failures_have_no_downgrade_and_cleanup(self) -> None:
        defects = {
            "nested": errors.NESTED_JOB_UNPROVEN,
            "probe_not_suspended": errors.NESTED_JOB_UNPROVEN,
            "probe_resumed": errors.NESTED_JOB_UNPROVEN,
            "probe_not_terminated": errors.NESTED_JOB_UNPROVEN,
            "probe_not_waited": errors.NESTED_JOB_UNPROVEN,
            "probe_not_closed": errors.NESTED_JOB_UNPROVEN,
            "pipe_direction": errors.NATIVE_CONTRACT_FAILURE,
            "job_query": errors.NATIVE_CONTRACT_FAILURE,
            "job_inheritable": errors.NATIVE_CONTRACT_FAILURE,
            "job_handle_mismatch": errors.NATIVE_CONTRACT_FAILURE,
            "token": errors.NATIVE_CONTRACT_FAILURE,
            "loopback": errors.NATIVE_CONTRACT_FAILURE,
            "sentinel": errors.NATIVE_CONTRACT_FAILURE,
            "process_handle_inheritable": errors.NATIVE_CONTRACT_FAILURE,
            "module_handle": errors.NATIVE_CONTRACT_FAILURE,
            "wow64": errors.NATIVE_CONTRACT_FAILURE,
            "host_site": errors.NATIVE_CONTRACT_FAILURE,
            "resume": errors.NATIVE_CONTRACT_FAILURE,
            "timeout": errors.WALL_TIMEOUT,
        }
        for defect, code in defects.items():
            with self.subTest(defect=defect):
                backend = _Backend(defect)
                with self.assertRaises(errors.Phase25SandboxError) as caught:
                    launcher.exercise_mock_launch(
                        blueprint=self.blueprint,
                        request_frame=self.request,
                        backend=backend,
                    )
                self.assertEqual(caught.exception.code, code)
                self.assertEqual(
                    backend.events[-5:],
                    [
                        "cleanup_terminate_wait",
                        "cleanup_close_handles",
                        "cleanup_remove_acls",
                        "cleanup_delete_profile",
                        "cleanup_verify_absent",
                    ],
                )

    def test_parent_outside_job_skips_sacrificial_probe_and_still_passes(self) -> None:
        backend = _Backend("parent_not_in_job")
        result = launcher.exercise_mock_launch(
            blueprint=self.blueprint,
            request_frame=self.request,
            backend=backend,
        )
        self.assertEqual(result.status, "PASS_SYNTHETIC_MOCK_ONLY")

    def test_child_handle_number_reuse_passes_only_when_original_object_absent(self) -> None:
        backend = _Backend("sentinel_reused_other_object")
        result = launcher.exercise_mock_launch(
            blueprint=self.blueprint,
            request_frame=self.request,
            backend=backend,
        )
        self.assertEqual(result.status, "PASS_SYNTHETIC_MOCK_ONLY")

    def test_partial_pipe_job_or_process_creation_always_runs_full_cleanup(self) -> None:
        for defect in (
            "pipes_created_then_raise",
            "job_created_then_raise",
            "process_created_then_raise",
        ):
            with self.subTest(defect=defect):
                backend = _Backend(defect)
                with self.assertRaises(errors.Phase25SandboxError) as caught:
                    launcher.exercise_mock_launch(
                        blueprint=self.blueprint,
                        request_frame=self.request,
                        backend=backend,
                    )
                self.assertEqual(caught.exception.code, errors.NATIVE_CONTRACT_FAILURE)
                self.assertEqual(
                    backend.events[-5:],
                    [
                        "cleanup_terminate_wait",
                        "cleanup_close_handles",
                        "cleanup_remove_acls",
                        "cleanup_delete_profile",
                        "cleanup_verify_absent",
                    ],
                )

    def test_cleanup_grace_after_run_deadline_does_not_reclassify_timely_run(self) -> None:
        clock = _MutableClock()
        backend = _Backend("cleanup_after_run_deadline", clock=clock)
        with mock.patch.object(launcher.time, "monotonic_ns", side_effect=clock):
            result = launcher.exercise_mock_launch(
                blueprint=self.blueprint,
                request_frame=self.request,
                backend=backend,
            )
        self.assertEqual(result.status, "PASS_SYNTHETIC_MOCK_ONLY")

    def test_cleanup_deadline_overrun_is_residual_even_when_steps_return_true(self) -> None:
        clock = _MutableClock()
        backend = _Backend("cleanup_overrun", clock=clock)
        with mock.patch.object(launcher.time, "monotonic_ns", side_effect=clock):
            with self.assertRaises(errors.Phase25SandboxError) as caught:
                launcher.exercise_mock_launch(
                    blueprint=self.blueprint,
                    request_frame=self.request,
                    backend=backend,
                )
        self.assertEqual(caught.exception.code, errors.RESIDUAL_STATE)
        self.assertEqual(
            backend.events[-5:],
            [
                "cleanup_terminate_wait",
                "cleanup_close_handles",
                "cleanup_remove_acls",
                "cleanup_delete_profile",
                "cleanup_verify_absent",
            ],
        )

    def test_cleanup_failure_overrides_success_with_residual_state(self) -> None:
        for defect in (
            "cleanup_kill",
            "cleanup_close",
            "cleanup_acl",
            "cleanup_profile",
            "cleanup_residual",
        ):
            with self.subTest(defect=defect):
                with self.assertRaises(errors.Phase25SandboxError) as caught:
                    launcher.exercise_mock_launch(
                        blueprint=self.blueprint,
                        request_frame=self.request,
                        backend=_Backend(defect),
                    )
                self.assertEqual(caught.exception.code, errors.RESIDUAL_STATE)

    def test_ctypes_layout_zero_capabilities_and_breakaway_mask(self) -> None:
        win32.assert_contract_constants()
        capabilities = win32.zero_capability_structure(1)
        self.assertFalse(bool(capabilities.Capabilities))
        self.assertEqual(capabilities.CapabilityCount, 0)
        self.assertEqual(capabilities.Reserved, 0)
        self.assertEqual(win32.JOB_OBJECT_FORBIDDEN_BREAKAWAY_FLAGS, 0x1800)
        maximum = win32.zero_capability_structure(win32.MAX_POINTER_VALUE)
        self.assertEqual(maximum.AppContainerSid, win32.MAX_POINTER_VALUE)
        for value in (
            True,
            0,
            -1,
            win32.MAX_POINTER_VALUE + 1,
            1 << 100,
        ):
            with self.subTest(value=repr(value)):
                with self.assertRaises(errors.Phase25SandboxError) as caught:
                    win32.zero_capability_structure(value)
                self.assertEqual(caught.exception.code, errors.POLICY_INVALID)

    def test_native_launch_and_binding_are_unconditionally_locked(self) -> None:
        for operation in (launcher.launch, win32.bind_operational_native_api):
            with self.assertRaises(errors.Phase25SandboxError) as caught:
                operation()
            self.assertEqual(caught.exception.code, errors.PREPARATION_ONLY)


if __name__ == "__main__":
    unittest.main()
