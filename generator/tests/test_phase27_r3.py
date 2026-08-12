from __future__ import annotations

import unittest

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
        terminal = (
            f"{sequence + 2000:064x}"
            if event == "ATTEMPT_TERMINAL_SHAPE_REQUESTED"
            else value_safety.UNSET_TERMINAL_CHECKSUM
        )
        result.append(
            (
                wal_contract.WAL_SCHEMA, wal_contract.WAL_VERSION,
                wal_contract.WAL_DOMAIN, wal_contract.HASH_ALGORITHM,
                wal_contract.AUTH_ALGORITHM, 1, ATTEMPT, OWNERSHIP, generation,
                sequence, event, effect, prior_digest, digest, prior_tag, tag,
                f"{sequence + 3000:064x}", terminal,
            )
        )
        prior_digest, prior_tag = digest, tag
    return tuple(result)


def step(effect: str, generation: int = 1):
    return (
        (generation, "STEP_PREPARED_DURABLE", effect),
        (generation, "STEP_INTENT_DURABLE", effect),
        (generation, "STEP_APPLIED_VERIFIED_DURABLE", effect),
    )


def cleanup(generation: int = 1):
    result = ()
    for effect in cleanup_contract.CLEANUP_EFFECT_CODES:
        result += step(effect, generation)
    return result


def validate(events):
    items = records(events)
    return wal_contract.validate_wal_chain_shape(
        items,
        len(items) * wal_contract.WAL_RECORD_FIXED_ENCODED_BYTES,
        1,
        ATTEMPT,
    )


def prefix_before_probe(effect: str, applied_before: tuple[str, ...], cleanup_mode: bool):
    events = ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),)
    for item in applied_before:
        events += step(item)
    if cleanup_mode:
        events += ((2, "RECOVERY_GENERATION_OPENED", wal_contract.NO_EFFECT),)
        events += ((2, "CONSTRUCTION_ABANDONED_FOR_CLEANUP", wal_contract.NO_EFFECT),)
        generation = 2
    else:
        generation = 1
    events += (
        (generation, "STEP_PREPARED_DURABLE", effect),
        (generation, "STEP_INTENT_DURABLE", effect),
        (generation, "SUPERVISOR_DEATH_OBSERVED", wal_contract.NO_EFFECT),
        (generation + 1, "RECOVERY_GENERATION_OPENED", wal_contract.NO_EFFECT),
    )
    return events, generation + 1


class Phase27R3Tests(unittest.TestCase):
    def test_each_valid_construction_probe_applied_advances_exact_current_effect(self):
        for index, effect in enumerate(wal_contract.CONSTRUCTION_EFFECTS):
            events, generation = prefix_before_probe(effect, wal_contract.CONSTRUCTION_EFFECTS[:index], False)
            events += ((generation, "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE", effect),)
            with self.subTest(index=index):
                self.assertEqual(validate(events), "VALID_UNTRUSTED_UNAUTHENTICATED_CHAIN_SHAPE_ONLY")

    def test_each_valid_cleanup_probe_applied_advances_exact_current_effect(self):
        for index, effect in enumerate(cleanup_contract.CLEANUP_EFFECT_CODES):
            events = ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),)
            for item in wal_contract.CONSTRUCTION_EFFECTS:
                events += step(item)
            for item in cleanup_contract.CLEANUP_EFFECT_CODES[:index]:
                events += step(item)
            events += (
                (1, "STEP_PREPARED_DURABLE", effect),
                (1, "STEP_INTENT_DURABLE", effect),
                (1, "SUPERVISOR_DEATH_OBSERVED", wal_contract.NO_EFFECT),
                (2, "RECOVERY_GENERATION_OPENED", wal_contract.NO_EFFECT),
                (2, "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE", effect),
            )
            with self.subTest(index=index):
                self.assertEqual(validate(events), "VALID_UNTRUSTED_UNAUTHENTICATED_CHAIN_SHAPE_ONLY")

    def test_wrong_construction_and_cleanup_probe_effects_reject(self):
        first = wal_contract.CONSTRUCTION_EFFECTS[0]
        events, generation = prefix_before_probe(first, (), False)
        with self.assertRaises(errors.Phase27PreparationError):
            validate(events + ((generation, "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE", wal_contract.CONSTRUCTION_EFFECTS[1]),))
        events = ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),)
        for item in wal_contract.CONSTRUCTION_EFFECTS:
            events += step(item)
        first_cleanup = cleanup_contract.CLEANUP_EFFECT_CODES[0]
        events += (
            (1, "STEP_PREPARED_DURABLE", first_cleanup),
            (1, "STEP_INTENT_DURABLE", first_cleanup),
            (1, "SUPERVISOR_DEATH_OBSERVED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_GENERATION_OPENED", wal_contract.NO_EFFECT),
        )
        with self.assertRaises(errors.Phase27PreparationError):
            validate(events + ((2, "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE", cleanup_contract.CLEANUP_EFFECT_CODES[1]),))

    def test_duplicate_probe_rejects(self):
        effect = wal_contract.CONSTRUCTION_EFFECTS[0]
        events, generation = prefix_before_probe(effect, (), False)
        events += (
            (generation, "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE", effect),
            (generation, "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE", effect),
        )
        with self.assertRaises(errors.Phase27PreparationError):
            validate(events)

    def test_cleanup_probe_before_cleanup_mode_rejects(self):
        effect = wal_contract.CONSTRUCTION_EFFECTS[0]
        events, generation = prefix_before_probe(effect, (), False)
        with self.assertRaises(errors.Phase27PreparationError):
            validate(events + ((generation, "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE", cleanup_contract.CLEANUP_EFFECT_CODES[0]),))

    def test_construction_probe_after_cleanup_started_rejects(self):
        events = ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),)
        for item in wal_contract.CONSTRUCTION_EFFECTS:
            events += step(item)
        cleanup_effect = cleanup_contract.CLEANUP_EFFECT_CODES[0]
        events += step(cleanup_effect)
        events += (
            (1, "SUPERVISOR_DEATH_OBSERVED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_GENERATION_OPENED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE", wal_contract.CONSTRUCTION_EFFECTS[-1]),
        )
        with self.assertRaises(errors.Phase27PreparationError):
            validate(events)

    def test_absent_probe_does_not_advance_and_same_effect_must_reprepare(self):
        effect = wal_contract.CONSTRUCTION_EFFECTS[0]
        events, generation = prefix_before_probe(effect, (), False)
        events += ((generation, "RECOVERY_PROBE_EFFECT_ABSENT", effect),)
        events += step(effect, generation)
        self.assertEqual(validate(events), "VALID_UNTRUSTED_UNAUTHENTICATED_CHAIN_SHAPE_ONLY")
        wrong = events[:-3] + step(wal_contract.CONSTRUCTION_EFFECTS[1], generation)
        with self.assertRaises(errors.Phase27PreparationError):
            validate(wrong)

    def test_terminal_requires_construction_complete_or_explicit_abandonment(self):
        direct_cleanup = (
            ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),)
            + cleanup()
            + ((1, "ATTEMPT_TERMINAL_SHAPE_REQUESTED", wal_contract.NO_EFFECT),)
        )
        with self.assertRaises(errors.Phase27PreparationError):
            validate(direct_cleanup)
        abandoned = (
            (1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),
            (1, "SUPERVISOR_DEATH_OBSERVED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_GENERATION_OPENED", wal_contract.NO_EFFECT),
            (2, "CONSTRUCTION_ABANDONED_FOR_CLEANUP", wal_contract.NO_EFFECT),
        ) + cleanup(2) + ((2, "ATTEMPT_TERMINAL_SHAPE_REQUESTED", wal_contract.NO_EFFECT),)
        self.assertEqual(validate(abandoned), "VALID_UNTRUSTED_UNAUTHENTICATED_CHAIN_SHAPE_ONLY")

    def test_abandonment_rejects_unresolved_intent_and_nonrecovery_context(self):
        effect = wal_contract.CONSTRUCTION_EFFECTS[0]
        unresolved = (
            (1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),
            (1, "STEP_PREPARED_DURABLE", effect),
            (1, "STEP_INTENT_DURABLE", effect),
            (1, "SUPERVISOR_DEATH_OBSERVED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_GENERATION_OPENED", wal_contract.NO_EFFECT),
            (2, "CONSTRUCTION_ABANDONED_FOR_CLEANUP", wal_contract.NO_EFFECT),
        )
        with self.assertRaises(errors.Phase27PreparationError):
            validate(unresolved)
        with self.assertRaises(errors.Phase27PreparationError):
            validate(((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT), (1, "CONSTRUCTION_ABANDONED_FOR_CLEANUP", wal_contract.NO_EFFECT)))

    def test_prepared_only_construction_probe_applied_rejects(self):
        effect = wal_contract.CONSTRUCTION_EFFECTS[0]
        events = (
            (1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),
            (1, "STEP_PREPARED_DURABLE", effect),
            (1, "SUPERVISOR_DEATH_OBSERVED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_GENERATION_OPENED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE", effect),
        )
        with self.assertRaises(errors.Phase27PreparationError):
            validate(events)

    def test_prepared_only_cleanup_probe_applied_rejects(self):
        events = ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),)
        for effect in wal_contract.CONSTRUCTION_EFFECTS:
            events += step(effect)
        cleanup_effect = cleanup_contract.CLEANUP_EFFECT_CODES[0]
        events += (
            (1, "STEP_PREPARED_DURABLE", cleanup_effect),
            (1, "SUPERVISOR_DEATH_OBSERVED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_GENERATION_OPENED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_PROBE_EFFECT_APPLIED_VERIFIED_DURABLE", cleanup_effect),
        )
        with self.assertRaises(errors.Phase27PreparationError):
            validate(events)

    def test_prepared_only_absent_then_reprepare_passes_for_both_modes(self):
        construction_effect = wal_contract.CONSTRUCTION_EFFECTS[0]
        construction = (
            (1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),
            (1, "STEP_PREPARED_DURABLE", construction_effect),
            (1, "SUPERVISOR_DEATH_OBSERVED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_GENERATION_OPENED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_PROBE_EFFECT_ABSENT", construction_effect),
        ) + step(construction_effect, 2)
        self.assertEqual(validate(construction), "VALID_UNTRUSTED_UNAUTHENTICATED_CHAIN_SHAPE_ONLY")

        cleanup_events = ((1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),)
        for effect in wal_contract.CONSTRUCTION_EFFECTS:
            cleanup_events += step(effect)
        cleanup_effect = cleanup_contract.CLEANUP_EFFECT_CODES[0]
        cleanup_events += (
            (1, "STEP_PREPARED_DURABLE", cleanup_effect),
            (1, "SUPERVISOR_DEATH_OBSERVED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_GENERATION_OPENED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_PROBE_EFFECT_ABSENT", cleanup_effect),
        ) + step(cleanup_effect, 2)
        self.assertEqual(validate(cleanup_events), "VALID_UNTRUSTED_UNAUTHENTICATED_CHAIN_SHAPE_ONLY")

    def test_construction_abandonment_is_one_shot(self):
        events = (
            (1, "ATTEMPT_OPENED", wal_contract.NO_EFFECT),
            (1, "SUPERVISOR_DEATH_OBSERVED", wal_contract.NO_EFFECT),
            (2, "RECOVERY_GENERATION_OPENED", wal_contract.NO_EFFECT),
            (2, "CONSTRUCTION_ABANDONED_FOR_CLEANUP", wal_contract.NO_EFFECT),
            (2, "CONSTRUCTION_ABANDONED_FOR_CLEANUP", wal_contract.NO_EFFECT),
        )
        with self.assertRaises(errors.Phase27PreparationError):
            validate(events)


if __name__ == "__main__":
    unittest.main()
