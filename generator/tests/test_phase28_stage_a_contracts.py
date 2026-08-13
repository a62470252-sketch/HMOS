from __future__ import annotations

from dataclasses import replace
import hashlib
import pickle
import sys
import unittest

sys.path.insert(0, str(__file__).rsplit("\\generator\\tests\\", 1)[0])

from generator.runtime.phase28_stage_a import errors, observation, pins, transport
from generator.runtime.phase28_stage_a.spdx_observer import ObservedSpdx


class Hostile:
    def __eq__(self, _other):
        raise AssertionError("callback")

    def __hash__(self):
        raise AssertionError("callback")

    def __bool__(self):
        raise AssertionError("callback")

    def __len__(self):
        raise AssertionError("callback")


def forged_record(**changes: object) -> observation.StageAObservation:
    archive = observation.ArchiveObservation(
        "cpython_archive",
        pins.PIN_BY_KEY["cpython_archive"].byte_size,
        pins.PIN_BY_KEY["cpython_archive"].sha256 or "",
        1,
        1,
        "0" * 64,
    )
    archives = tuple(
        replace(
            archive,
            key=key,
            byte_size=pins.PIN_BY_KEY[key].byte_size,
            sha256=pins.PIN_BY_KEY[key].sha256 or "",
        )
        for key in pins.ARCHIVE_KEYS
    )
    spdx = ObservedSpdx(15_341, "1" * 64, "SPDX-2.3", "SPDXRef-DOCUMENT", 1, 0, 1, True, True)
    values: dict[str, object] = {
        "status": "UNTRUSTED_OBSERVATION_NO_AUTHORITY",
        "archives": archives,
        "spdx": spdx,
        "artifact_count": 4,
        "archive_count": 3,
        "live_acquisition_unlocked": False,
        "extraction_unlocked": False,
        "readiness_granted": False,
        "authority_granted": False,
    }
    values.update(changes)
    return observation.StageAObservation(**values)


class ContractTests(unittest.TestCase):
    def test_exact_four_pins_and_endpoint_policy(self):
        selected = pins.validate_all_pins()
        self.assertEqual(len(selected), 4)
        self.assertEqual({item.host for item in selected}, {"www.python.org", "files.pythonhosted.org"})
        self.assertTrue(all(item.url == f"https://{item.host}{item.path}" for item in selected))
        self.assertTrue(all(item.max_bytes == item.byte_size for item in selected))
        self.assertEqual(pins.ACQUISITION_POLICY, pins.AcquisitionPolicy("https", False, False, False, 4))

    def test_archive_publication_pins_exact(self):
        expected = {
            "cpython_archive": (11_009_825, "d1f04d990aee1253d8569e8e5104e30fa9f5fa830899f14843448872d936a2cf"),
            "numpy_archive": (12_779_090, "00dc4e846108a382c5869e77c6ed514394bdeb3403461d25a829711041217d5b"),
            "opencv_archive": (41_028_030, "cbed65415b8f6a9541c705afe3e64795840524d0ff3bc58f507826284a1dc64b"),
        }
        self.assertEqual(
            {key: (pins.PIN_BY_KEY[key].byte_size, pins.PIN_BY_KEY[key].sha256) for key in pins.ARCHIVE_KEYS},
            expected,
        )

    def test_endpoint_substitutions_rejected(self):
        base = pins.PIN_BY_KEY["cpython_archive"]
        variants = (
            replace(base, url=base.url.replace("https:", "http:")),
            replace(base, url="https://user@www.python.org" + base.path),
            replace(base, url="https://www.python.org:443" + base.path),
            replace(base, url=base.url + "?x=1"),
            replace(base, url=base.url + "#x"),
            replace(base, url="https://example.invalid" + base.path),
            replace(base, byte_size=base.byte_size - 1, max_bytes=base.byte_size - 1),
            replace(base, sha256="0" * 64),
        )
        for item in variants:
            with self.assertRaises(errors.Phase28StageAError):
                pins.validate_pin(item)

    def test_hostile_transport_and_fixed_fail_surfaces(self):
        for value in (Hostile(), bytearray(), memoryview(b"x"), lambda: b"x"):
            with self.assertRaisesRegex(errors.Phase28StageAError, errors.ARTIFACT_INVALID):
                transport.observe_injected_bytes(pins.PIN_BY_KEY["cpython_archive"], value)
        for function in (transport.acquire_live, observation.acquire_and_observe_live, observation.extract_or_build):
            with self.assertRaisesRegex(errors.Phase28StageAError, errors.PREPARATION_ONLY):
                function(Hostile(), callback=Hostile())

    def test_spdx_digest_observed_not_publication_pin(self):
        pin = pins.PIN_BY_KEY[pins.SPDX_KEY]
        payload = b"x" * pin.byte_size
        result = transport.observe_injected_bytes(pin, transport.InjectedArtifact(pin.key, payload))
        self.assertEqual(result.sha256, hashlib.sha256(payload).hexdigest())
        self.assertFalse(result.publication_pin_matched)

    def test_raw_repr_and_serialization_redacted(self):
        value = transport.InjectedArtifact("caller-secret", b"caller-secret")
        self.assertEqual(repr(value), "InjectedArtifact(<redacted>)")
        with self.assertRaisesRegex(TypeError, "RAW_SERIALIZATION_DENIED"):
            pickle.dumps(value)

    def test_sink_only_reconstructs_untrusted_no_authority(self):
        supplied = forged_record()
        sink = observation.MemoryObservationSink()
        sink.store(supplied)
        stored = sink.read()
        self.assertIsNot(stored, supplied)
        self.assertEqual(stored.status, "UNTRUSTED_OBSERVATION_NO_AUTHORITY")
        self.assertFalse(stored.live_acquisition_unlocked)
        self.assertFalse(stored.extraction_unlocked)
        self.assertFalse(stored.readiness_granted)
        self.assertFalse(stored.authority_granted)

    def test_sink_rejects_forged_flags_and_hostile_fields(self):
        cases = (
            forged_record(live_acquisition_unlocked=True),
            forged_record(extraction_unlocked=True),
            forged_record(readiness_granted=True),
            forged_record(authority_granted=True),
            forged_record(artifact_count=True),
            forged_record(status=Hostile()),
        )
        for value in cases:
            with self.subTest(kind=type(value.status).__name__):
                with self.assertRaisesRegex(errors.Phase28StageAError, errors.ARTIFACT_INVALID):
                    observation.MemoryObservationSink().store(value)

    def test_object_new_and_setattr_cannot_forge_stored_authority(self):
        raw = object.__new__(observation.StageAObservation)
        with self.assertRaisesRegex(errors.Phase28StageAError, errors.ARTIFACT_INVALID):
            observation.MemoryObservationSink().store(raw)
        changed = forged_record()
        object.__setattr__(changed, "authority_granted", True)
        with self.assertRaisesRegex(errors.Phase28StageAError, errors.ARTIFACT_INVALID):
            observation.MemoryObservationSink().store(changed)
        with self.assertRaisesRegex(errors.Phase28StageAError, errors.ARTIFACT_INVALID):
            observation.MemoryObservationSink().store(Hostile())

    def test_nested_object_new_records_fail_with_fixed_error_only(self):
        incomplete_archive = object.__new__(observation.ArchiveObservation)
        archives = list(forged_record().archives)
        archives[0] = incomplete_archive
        incomplete_spdx = object.__new__(ObservedSpdx)
        for record in (
            forged_record(archives=tuple(archives)),
            forged_record(spdx=incomplete_spdx),
        ):
            with self.subTest(nested=type(record.archives[0]).__name__):
                with self.assertRaises(errors.Phase28StageAError) as raised:
                    observation.MemoryObservationSink().store(record)
                self.assertEqual(str(raised.exception), errors.ARTIFACT_INVALID)
                self.assertEqual(raised.exception.args, (errors.ARTIFACT_INVALID,))

    def test_module_callable_inventory_has_no_authority_minter(self):
        callable_names = {
            name for name, value in vars(observation).items() if callable(value)
        }
        self.assertEqual(
            callable_names,
            {
                "ArchiveObservation",
                "InjectedArtifact",
                "MemoryObservationSink",
                "ObservedSpdx",
                "StageAObservation",
                "_OpaqueAggregate",
                "_reconstruct_untrusted",
                "_sha256",
                "_validate_archive",
                "_validate_spdx",
                "acquire_and_observe_live",
                "dataclass",
                "extract_or_build",
                "observe_cpython_spdx",
                "observe_injected_bytes",
                "observe_raw_zip",
                "observe_stage_a",
                "validate_all_pins",
            },
        )
        self.assertFalse(any(any(token in name.casefold() for token in ("authentic", "accept", "mint", "factory")) for name in callable_names))
        direct = observation._reconstruct_untrusted(forged_record())
        self.assertEqual(direct.status, "UNTRUSTED_OBSERVATION_NO_AUTHORITY")
        self.assertEqual(
            (direct.live_acquisition_unlocked, direct.extraction_unlocked, direct.readiness_granted, direct.authority_granted),
            (False, False, False, False),
        )


if __name__ == "__main__":
    unittest.main()
