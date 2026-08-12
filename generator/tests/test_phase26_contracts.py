from __future__ import annotations

import ctypes
import unittest

from generator.runtime.phase26_sandbox import abi_contract
from generator.runtime.phase26_sandbox import cleanup_contract
from generator.runtime.phase26_sandbox import errors
from generator.runtime.phase26_sandbox import evidence_schemas as schemas
from generator.runtime.phase26_sandbox import job_policy
from generator.runtime.phase26_sandbox import trusted_contracts


class Phase26ContractTests(unittest.TestCase):
    def test_module_cap_rejects_hostile_comparison_without_dispatch(self):
        calls = []

        class HostileCap:
            def __ne__(self, _other):
                calls.append("called")
                return False

        value = schemas.ModuleEvidence(True, 1, HostileCap(), True, True, False)
        with self.assertRaisesRegex(errors.Phase26PreparationError, errors.EVIDENCE_INVALID):
            schemas.validate_module_evidence(value)
        self.assertEqual(calls, [])

    def test_listener_bool_rejects_hostile_truth_without_dispatch(self):
        calls = []

        class HostileBool:
            def __bool__(self):
                calls.append("called")
                return True

        value = schemas.ListenerEvidence(0, 0, 0, 0, HostileBool(), True, True)
        with self.assertRaisesRegex(errors.Phase26PreparationError, errors.EVIDENCE_INVALID):
            schemas.validate_listener_evidence(value)
        self.assertEqual(calls, [])

    def test_x64_abi_contract(self):
        self.assertEqual(
            abi_contract.assert_x64_abi_contract(),
            "PASS_PURE_X64_ABI_CONTRACT",
        )

    def test_file_standard_info_exact_layout(self):
        self.assertEqual(ctypes.sizeof(abi_contract.FILE_STANDARD_INFO), 24)
        self.assertEqual(abi_contract.FILE_STANDARD_INFO.NumberOfLinks.offset, 16)
        self.assertEqual(abi_contract.FILE_STANDARD_INFO.DeletePending.offset, 20)
        self.assertEqual(abi_contract.FILE_STANDARD_INFO.Directory.offset, 21)

    def test_child_policy_is_dword_four_bytes(self):
        self.assertEqual(ctypes.sizeof(abi_contract.CHILD_PROCESS_POLICY_VALUE_TYPE), 4)
        self.assertEqual(abi_contract.CHILD_PROCESS_POLICY_VALUE_SIZE, 4)
        self.assertEqual(
            abi_contract.CHILD_PROCESS_POLICY_BACKING_LIFETIME,
            "CALLER_OWNED_DWORD_ALIVE_THROUGH_CREATEPROCESS_UNTIL_ATTRIBUTE_LIST_DELETE",
        )

    def test_variable_token_protocol_is_explicit(self):
        self.assertEqual(
            abi_contract.VARIABLE_TOKEN_INFORMATION_CLASSES,
            (abi_contract.TokenAppContainerSid, abi_contract.TokenCapabilities),
        )
        self.assertIn("QUERY_NULL_BUFFER_ZERO_LENGTH", abi_contract.GET_TOKEN_INFORMATION_PROTOCOL)
        self.assertIn(
            "KEEP_BACKING_BUFFER_ALIVE_THROUGH_SID_COMPARISON",
            abi_contract.GET_TOKEN_INFORMATION_PROTOCOL,
        )

    def test_appcontainer_config_heapfree_contract(self):
        item = abi_contract.GET_APPCONTAINER_CONFIG_OWNERSHIP
        self.assertEqual(item.release_api, "HeapFree")
        self.assertEqual(item.allocation_heap, "GetProcessHeap")
        self.assertTrue(item.release_each_nonnull_sid_with_heapfree)
        self.assertTrue(item.release_sid_array_with_heapfree)
        self.assertTrue(item.release_on_success_failure_and_partial_iteration)
        self.assertTrue(item.release_order_sids_then_array)

    def test_cleanup_order_retains_target_handles_through_restore(self):
        steps = cleanup_contract.cleanup_order()
        codes = tuple(step.code for step in steps)
        self.assertLess(codes.index("RESTORE_BUNDLE_DACL_OWNER_AND_GROUP_USING_HELD_TARGET_HANDLES"), codes.index("CLOSE_ACL_TREE_ROOT_AND_INSPECTION_HANDLES_AFTER_RESTORE"))
        self.assertLess(codes.index("RESTORE_PROFILE_DACL_OWNER_AND_GROUP_USING_HELD_TARGET_HANDLES"), codes.index("CLOSE_ACL_TREE_ROOT_AND_INSPECTION_HANDLES_AFTER_RESTORE"))
        self.assertTrue(all(step.attempt_even_after_prior_failure for step in steps))
        self.assertFalse(cleanup_contract.THREAD_WATCHDOG_ALLOWED)
        self.assertTrue(cleanup_contract.RETRY_OWNERSHIP_RETAINED_UNTIL_PROFILE_ABSENCE_PROVEN)

    def test_phase27_wal_is_unaccepted_and_required(self):
        self.assertTrue(cleanup_contract.WAL_REQUIRED)
        self.assertFalse(cleanup_contract.WAL_ACCEPTED)
        with self.assertRaisesRegex(errors.Phase26PreparationError, errors.UNSET_BLOCKER):
            cleanup_contract.require_phase27_supervisor_wal()

    def test_job_policies_are_only_proposed(self):
        policies = job_policy.proposed_job_policies()
        self.assertEqual(len(policies), 8)
        self.assertFalse(job_policy.POLICIES_ACCEPTED)
        self.assertEqual(job_policy.POLICY_STATUS, "PROPOSED_UNACCEPTED_PHASE27_MEASUREMENT_REQUIRED")
        self.assertTrue(all(item.thread_watchdog_allowed is False for item in policies))
        with self.assertRaisesRegex(errors.Phase26PreparationError, errors.UNSET_BLOCKER):
            job_policy.require_accepted_job_policies()

    def test_all_trust_observations_remain_unset(self):
        self.assertEqual(trusted_contracts.CPYTHON_SPDX_SIZE_BYTES, 15_341)
        self.assertTrue(trusted_contracts.CPYTHON_SPDX_URL.startswith("https://www.python.org/"))
        self.assertEqual(trusted_contracts.CPYTHON_SPDX_SHA256, trusted_contracts.UNSET)
        self.assertEqual(trusted_contracts.CPYTHON_ARCHIVE_TOPOLOGY_SHA256, trusted_contracts.UNSET)
        self.assertEqual(trusted_contracts.NUMPY_ARCHIVE_TOPOLOGY_SHA256, trusted_contracts.UNSET)
        self.assertEqual(trusted_contracts.OPENCV_ARCHIVE_TOPOLOGY_SHA256, trusted_contracts.UNSET)
        state = trusted_contracts.review_state()
        self.assertFalse(any((state.exact_archive_topologies_set, state.cpython_spdx_sha256_set, state.phase27_supervisor_wal_accepted, state.operational_backend_accepted)))

    def test_module_schema_exact_cap_and_redacted_repr(self):
        value = schemas.ModuleEvidence(True, 512, 512, True, True, False)
        self.assertIs(schemas.validate_module_evidence(value), value)
        self.assertNotIn("512", repr(value))
        with self.assertRaises(TypeError):
            value.__reduce__()
        with self.assertRaises(errors.Phase26PreparationError):
            schemas.validate_module_evidence(schemas.ModuleEvidence(True, 513, 512, True, True, False))

    def test_listener_acl_profile_tree_schemas(self):
        listener = schemas.ListenerEvidence(0, 0, 0, 0, True, True, True)
        acl = schemas.AclEvidence(True, True, True, True, True, True, True, True, False)
        profile = schemas.ProfileEvidence(True, False, True, 0, True, True, True, True, False)
        tree = schemas.TreeEvidence(True, True, True, True, True, 0, True, False)
        self.assertIs(schemas.validate_listener_evidence(listener), listener)
        self.assertIs(schemas.validate_acl_evidence(acl), acl)
        self.assertIs(schemas.validate_profile_evidence(profile), profile)
        self.assertIs(schemas.validate_tree_evidence(tree), tree)
        self.assertTrue(all("REDACTED" in repr(value) for value in (listener, acl, profile, tree)))

    def test_acl_write_owner_is_mandatory(self):
        value = schemas.AclEvidence(True, True, True, True, True, True, True, False, False)
        with self.assertRaises(errors.Phase26PreparationError):
            schemas.validate_acl_evidence(value)


if __name__ == "__main__":
    unittest.main()
