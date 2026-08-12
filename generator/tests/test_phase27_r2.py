from __future__ import annotations

import itertools
import unittest

from generator.runtime.phase27_supervisor_wal import binary_record
from generator.runtime.phase27_supervisor_wal import cleanup_contract
from generator.runtime.phase27_supervisor_wal import errors
from generator.runtime.phase27_supervisor_wal import value_safety
from generator.runtime.phase27_supervisor_wal import wal_contract


ATTEMPT = "a" * 64
OWNERSHIP = "b" * 64


def records(events: tuple[tuple[int, str, str], ...]) -> tuple[tuple, ...]:
    result = []
    prior_digest = value_safety.ZERO_DIGEST
    prior_tag = value_safety.ZERO_DIGEST
    for sequence, (generation, event, effect) in enumerate(events, start=1):
        digest = f"{sequence:064x}"
        tag = f"{sequence + 1000:064x}"
        terminal = (f"{sequence + 2000:064x}" if event == "ATTEMPT_TERMINAL_SHAPE_REQUESTED" else value_safety.UNSET_TERMINAL_CHECKSUM)
        result.append((wal_contract.WAL_SCHEMA, wal_contract.WAL_VERSION, wal_contract.WAL_DOMAIN, wal_contract.HASH_ALGORITHM, wal_contract.AUTH_ALGORITHM, 1, ATTEMPT, OWNERSHIP, generation, sequence, event, effect, prior_digest, digest, prior_tag, tag, f"{sequence + 3000:064x}", terminal))
        prior_digest, prior_tag = digest, tag
    return tuple(result)


def step_events(effect: str, outcome: str = "STEP_APPLIED_VERIFIED_DURABLE", generation: int = 1):
    return ((generation, "STEP_PREPARED_DURABLE", effect), (generation, "STEP_INTENT_DURABLE", effect), (generation, outcome, effect))


def cleanup_events(failure_index: int | None = None, generation: int = 1):
    result = ()
    for index, effect in enumerate(cleanup_contract.CLEANUP_EFFECT_CODES):
        outcome = "STEP_FAILED" if index == failure_index else "STEP_APPLIED_VERIFIED_DURABLE"
        result += step_events(effect, outcome, generation)
    return result


def validate(events):
    recs = records(events)
    return wal_contract.validate_wal_chain_shape(recs, len(recs) * wal_contract.WAL_RECORD_FIXED_ENCODED_BYTES, 1, ATTEMPT)


class Phase27R2Tests(unittest.TestCase):
    def test_cleanup_job_handle_count_is_exactly_one_one_zero(self):
        steps = cleanup_contract.cleanup_steps()
        self.assertEqual(tuple(item[4] for item in steps[:3]), (1, 1, 0))
        self.assertIn("QUERY_JOB", steps[1][1])
        self.assertIn("JOB_HANDLES", steps[2][1])
        self.assertFalse(cleanup_contract.NORMAL_CLEANUP_USES_KILL_ON_LAST_HANDLE_CLOSE_AS_PROOF)
        self.assertTrue(cleanup_contract.SUPERVISOR_DEATH_EMERGENCY_LAST_HANDLE_CLOSE_CONTAINMENT)

    def test_exact_construction_order_passes(self):
        events = ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),)
        for effect in wal_contract.CONSTRUCTION_EFFECTS:
            events += step_events(effect)
        self.assertEqual(validate(events), "VALID_UNTRUSTED_UNAUTHENTICATED_CHAIN_SHAPE_ONLY")

    def test_all_noncanonical_construction_permutations_reject(self):
        expected = wal_contract.CONSTRUCTION_EFFECTS
        for permutation in itertools.permutations(expected):
            if permutation == expected:
                continue
            events = ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),)
            for effect in permutation:
                events += step_events(effect)
            with self.assertRaises(errors.Phase27PreparationError):
                validate(events)

    def test_construction_duplicate_skip_and_post_cleanup_reject(self):
        cases = ((wal_contract.CONSTRUCTION_EFFECTS[0], wal_contract.CONSTRUCTION_EFFECTS[0]), (wal_contract.CONSTRUCTION_EFFECTS[1],))
        for case in cases:
            events = ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),)
            for effect in case:
                events += step_events(effect)
            with self.assertRaises(errors.Phase27PreparationError):
                validate(events)
        events = ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),) + step_events(cleanup_contract.CLEANUP_EFFECT_CODES[0]) + step_events(wal_contract.CONSTRUCTION_EFFECTS[0])
        with self.assertRaises(errors.Phase27PreparationError):
            validate(events)

    def test_cleanup_individual_failures_attempt_all_and_block_terminal_shape(self):
        for failure_index in range(9):
            base = ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),)
            for effect in wal_contract.CONSTRUCTION_EFFECTS:
                base += step_events(effect)
            base += cleanup_events(failure_index)
            with self.subTest(failure=failure_index):
                self.assertEqual(validate(base), "VALID_UNTRUSTED_UNAUTHENTICATED_CHAIN_SHAPE_ONLY")
                with self.assertRaises(errors.Phase27PreparationError):
                    validate(base + ((1, "ATTEMPT_TERMINAL_SHAPE_REQUESTED", wal_contract.NO_EFFECT),))

    def test_terminal_shape_is_untrusted_and_absorbing(self):
        events = ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),)
        for effect in wal_contract.CONSTRUCTION_EFFECTS:
            events += step_events(effect)
        events += cleanup_events()
        events += ((1, "ATTEMPT_TERMINAL_SHAPE_REQUESTED", wal_contract.NO_EFFECT),)
        status = validate(events)
        self.assertEqual(status, "VALID_UNTRUSTED_UNAUTHENTICATED_CHAIN_SHAPE_ONLY")
        self.assertNotIn("PASS", status)
        self.assertNotIn("SEALED", status)
        with self.assertRaises(errors.Phase27PreparationError):
            validate(events + ((1, "HELPER_DEATH_OBSERVED", wal_contract.NO_EFFECT),))

    def test_max_bound_and_max_plus_one_reject_before_record_access(self):
        class HostileRecord:
            calls = 0
            def __getattribute__(self, name):
                type(self).calls += 1
                raise AssertionError(name)
        max_records = (HostileRecord(),) * wal_contract.MAX_WAL_RECORDS
        with self.assertRaises(errors.Phase27PreparationError):
            wal_contract.validate_wal_chain_shape(max_records, wal_contract.MAX_WAL_ENCODED_BYTES, 1, ATTEMPT)
        self.assertEqual(HostileRecord.calls, 0)
        too_many = (HostileRecord(),) * (wal_contract.MAX_WAL_RECORDS + 1)
        with self.assertRaisesRegex(errors.Phase27PreparationError, errors.CHAIN_TOO_LARGE):
            wal_contract.validate_wal_chain_shape(too_many, wal_contract.MAX_WAL_ENCODED_BYTES, 1, ATTEMPT)
        self.assertEqual(HostileRecord.calls, 0)

    def test_encoded_byte_bounds(self):
        recs = records(((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),))
        for size in (wal_contract.WAL_RECORD_FIXED_ENCODED_BYTES - 1, wal_contract.MAX_WAL_ENCODED_BYTES + 1):
            with self.subTest(size=size):
                with self.assertRaisesRegex(errors.Phase27PreparationError, errors.CHAIN_TOO_LARGE):
                    wal_contract.validate_wal_chain_shape(recs, size, 1, ATTEMPT)

    def test_record_status_is_never_pass_or_seal_authority(self):
        record = records(((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),))[0]
        status = wal_contract.validate_wal_record(record)
        self.assertEqual(status, "VALID_UNTRUSTED_UNAUTHENTICATED_RECORD_SHAPE_ONLY")
        self.assertNotIn("PASS", status)
        self.assertNotIn("SEAL", status)

    def test_every_binary_event_effect_flag_combination(self):
        for event_id, effect_id, flag in itertools.product(tuple(binary_record.EVENT_IDS), tuple(binary_record.EFFECT_IDS), (0, 1)):
            event = binary_record.EVENT_IDS[event_id]
            effect = binary_record.EFFECT_IDS[effect_id]
            expected = wal_contract.event_effect_compatible(event, effect) and ((event == "ATTEMPT_TERMINAL_SHAPE_REQUESTED") is (flag == 1))
            self.assertIs(binary_record.pair_is_canonical(event_id, effect_id, flag), expected)

    def test_every_binary_truncation_and_trailing_byte_reject(self):
        frame = make_frame(1, 0, 0)
        self.assertEqual(len(frame), binary_record.EXACT_FRAME_BYTES)
        for size in range(len(frame)):
            with self.subTest(size=size):
                with self.assertRaisesRegex(errors.Phase27PreparationError, errors.SCHEMA_INVALID):
                    binary_record.parse_fixed_frame(frame[:size])
        with self.assertRaisesRegex(errors.Phase27PreparationError, errors.SCHEMA_INVALID):
            binary_record.parse_fixed_frame(frame + b"\0")


def make_frame(event_id: int, effect_id: int, flag: int) -> bytes:
    return binary_record.MAGIC + bytes((binary_record.VERSION, event_id, effect_id, flag)) + (1).to_bytes(8, "big") + (1).to_bytes(8, "big") + (1).to_bytes(8, "big") + bytes(range(binary_record.DIGEST_BYTES)) * binary_record.DIGEST_COUNT


if __name__ == "__main__":
    unittest.main()
