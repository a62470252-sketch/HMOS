from __future__ import annotations

import copy
import pickle
import unittest

from generator.runtime.phase27_supervisor_wal import capability_contract
from generator.runtime.phase27_supervisor_wal import errors
from generator.runtime.phase27_supervisor_wal import supervisor_contract
from generator.runtime.phase27_supervisor_wal import value_safety
from generator.runtime.phase27_supervisor_wal import wal_contract


class Hostile:
    calls = 0

    def called(self, *_args, **_kwargs):
        type(self).calls += 1
        raise AssertionError("hostile callback")

    __contains__ = called
    __bool__ = called
    __eq__ = called
    __lt__ = called
    __hash__ = called
    __len__ = called
    __iter__ = called
    __index__ = called
    __bytes__ = called
    __fspath__ = called
    __reduce__ = called
    __reduce_ex__ = called
    __getstate__ = called
    __setstate__ = called
    __copy__ = called
    __deepcopy__ = called


class IntSubclass(int):
    pass


class StrSubclass(str):
    pass


class Phase27HostileTests(unittest.TestCase):
    def setUp(self):
        Hostile.calls = 0

    def test_public_value_validators_reject_hostile_without_callback(self):
        calls = (
            lambda: value_safety.require_exact_str(Hostile()),
            lambda: value_safety.require_exact_bool(Hostile()),
            lambda: value_safety.require_positive_int(Hostile()),
            lambda: value_safety.require_nonnegative_int(Hostile()),
            lambda: value_safety.require_digest(Hostile()),
            lambda: value_safety.require_exact_tuple(Hostile(), 1),
        )
        for call in calls:
            with self.subTest(call=call):
                with self.assertRaisesRegex(errors.Phase27PreparationError, errors.SCHEMA_INVALID):
                    call()
        self.assertEqual(Hostile.calls, 0)

    def test_no_public_caller_policy_surface_exists(self):
        with self.assertRaisesRegex(TypeError, "positional"):
            value_safety.require_exact_str("x", Hostile())
        self.assertEqual(Hostile.calls, 0)

    def test_internal_membership_checks_type_before_membership(self):
        frame = (supervisor_contract.PROTOCOL_SCHEMA, supervisor_contract.PROTOCOL_DOMAIN, Hostile(), "HELPER_READY", 1, "a" * 64, 1, ())
        with self.assertRaisesRegex(errors.Phase27PreparationError, errors.SCHEMA_INVALID):
            supervisor_contract.validate_protocol_frame(frame)
        self.assertFalse(wal_contract.event_effect_compatible(Hostile(), wal_contract.NO_EFFECT))
        self.assertFalse(wal_contract.event_effect_compatible("ATTEMPT_OPENED", Hostile()))
        self.assertEqual(Hostile.calls, 0)

    def test_bool_int_and_str_subclasses_rejected(self):
        for value in (True, IntSubclass(1)):
            with self.subTest(value=value):
                with self.assertRaises(errors.Phase27PreparationError):
                    value_safety.require_positive_int(value)
        with self.assertRaises(errors.Phase27PreparationError):
            value_safety.require_exact_str(StrSubclass("x"))

    def test_object_new_capability_bypass_is_redacted_and_inert(self):
        value = object.__new__(capability_contract.OpaqueCapability)
        self.assertEqual(repr(value), "OpaqueCapability(status='REDACTED_NO_AUTHORITY')")
        operations = (
            lambda: bool(value), lambda: value == value, lambda: pickle.dumps(value),
            lambda: copy.copy(value), lambda: copy.deepcopy(value),
            lambda: value.__getstate__(), lambda: value.__setstate__(()),
        )
        for operation in operations:
            with self.subTest(operation=operation):
                with self.assertRaisesRegex(errors.Phase27PreparationError, errors.PREPARATION_ONLY):
                    operation()

    def test_error_is_fixed_and_redacted(self):
        error = errors.Phase27PreparationError(StrSubclass("caller-secret"))
        self.assertEqual(error.code, errors.UNEXPECTED_FAILURE)
        self.assertEqual(str(error), errors.UNEXPECTED_FAILURE)
        self.assertNotIn("caller-secret", repr(error))


if __name__ == "__main__":
    unittest.main()
