from __future__ import annotations

import unittest

from generator.runtime.phase27_supervisor_wal import attempt_contract
from generator.runtime.phase27_supervisor_wal import durability_contract
from generator.runtime.phase27_supervisor_wal import errors
from generator.runtime.phase27_supervisor_wal import guardian_contract
from generator.runtime.phase27_supervisor_wal import identity_contract
from generator.runtime.phase27_supervisor_wal import recovery_contract
from generator.runtime.phase27_supervisor_wal import residual_contract
from generator.runtime.phase27_supervisor_wal import supervisor_contract
from generator.runtime.phase27_supervisor_wal import vault_contract


class Phase27ContractTests(unittest.TestCase):
    def test_guardian_and_supervisor_requirements(self):
        self.assertIn("PASS_GUARDIAN", guardian_contract.assert_guardian_requirements())
        self.assertIn("PASS_SUPERVISOR", supervisor_contract.assert_supervisor_invariants())
        self.assertFalse(guardian_contract.GUARDIAN_OWNS_JOB_HANDLE)
        self.assertTrue(guardian_contract.SUPERVISOR_OWNS_EXACTLY_ONE_FINAL_JOB_HANDLE)
        self.assertFalse(supervisor_contract.JOB_NOTIFICATION_IS_PROOF)
        self.assertFalse(supervisor_contract.PID_ALONE_IS_PROOF)

    def test_protocol_reconstructs_owned_empty_payload(self):
        frame = (
            supervisor_contract.PROTOCOL_SCHEMA,
            supervisor_contract.PROTOCOL_DOMAIN,
            "HELPER_TO_SUPERVISOR",
            "HELPER_READY", 1, "a" * 64, 1, (),
        )
        result = supervisor_contract.validate_protocol_frame(frame)
        self.assertEqual(result, frame)
        self.assertIsNot(result, frame)
        with self.assertRaises(errors.Phase27PreparationError):
            supervisor_contract.validate_protocol_frame(list(frame))

    def test_vault_split_and_crypto_are_unimplemented(self):
        self.assertIn("PASS_TWO_STORE", vault_contract.assert_store_separation())
        self.assertEqual(vault_contract.RECOVERY_VAULT_STATUS, "REQUIRED_BUT_UNIMPLEMENTED")
        self.assertEqual(vault_contract.AGGREGATE_MAC_STATUS, "REQUIRED_BUT_UNIMPLEMENTED")
        self.assertFalse(vault_contract.COMMITMENTS_CAN_RESTORE_RAW_STATE)
        self.assertFalse(vault_contract.KEY_AND_SALT_ADJACENT_STORAGE_ALLOWED)

    def test_durability_and_attempt_requirements_unimplemented(self):
        self.assertIn("UNIMPLEMENTED", durability_contract.assert_durability_requirements())
        self.assertIn("UNIMPLEMENTED", attempt_contract.assert_attempt_requirements())
        self.assertFalse(durability_contract.WRITE_SUCCESS_COUNTS_AS_DURABILITY)
        self.assertTrue(durability_contract.RECOVERY_MUST_PROBE_CURRENT_STATE)
        self.assertFalse(attempt_contract.PID_OR_LOCKFILE_COUNTS_AS_LEASE)

    def test_startup_zero_one_or_quarantine(self):
        base = (recovery_contract.STARTUP_SCHEMA, 0, "VALID_AUTHENTICATED", "KNOWN_EXACT", "UNAMBIGUOUS", "KNOWN_EXACT", False, False)
        self.assertEqual(recovery_contract.classify_startup_summary(base), recovery_contract.NO_ACTIVE)
        self.assertEqual(recovery_contract.classify_startup_summary(base[:1] + (1,) + base[2:]), recovery_contract.RECOVER_ONE)
        cases = (
            base[:1] + (2,) + base[2:], base[:2] + ("BAD_AUTH_OR_CHAIN",) + base[3:],
            base[:3] + ("UNKNOWN",) + base[4:], base[:4] + ("AMBIGUOUS",) + base[5:],
            base[:5] + ("UNKNOWN",) + base[6:], base[:6] + (True,) + base[7:], base[:7] + (True,),
        )
        for case in cases:
            with self.subTest(case=case[1:]):
                self.assertEqual(recovery_contract.classify_startup_summary(case), recovery_contract.QUARANTINE)

    def test_identity_reopen_all_exact_proofs_required(self):
        self.assertIn("EXACT_IDENTITY", identity_contract.classify_reopen_proof((True,) * 7))
        for index in range(7):
            values = [True] * 7
            values[index] = False
            with self.subTest(index=index):
                self.assertIn("QUARANTINE", identity_contract.classify_reopen_proof(tuple(values)))

    def test_all_nine_residual_classes_require_exact_zero_int(self):
        self.assertIn("ZERO_RESIDUAL", residual_contract.validate_zero_residual_counts((0,) * 9))
        for index in range(9):
            values = [0] * 9
            values[index] = 1
            with self.subTest(index=index):
                with self.assertRaisesRegex(errors.Phase27PreparationError, errors.RESIDUAL_STATE_PRESENT):
                    residual_contract.validate_zero_residual_counts(tuple(values))
        with self.assertRaisesRegex(errors.Phase27PreparationError, errors.RESIDUAL_STATE_PRESENT):
            residual_contract.validate_zero_residual_counts((False,) + (0,) * 8)


if __name__ == "__main__":
    unittest.main()
