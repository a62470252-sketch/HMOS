from __future__ import annotations

import ast
from copy import copy
from pathlib import Path
import pickle
import sys
import unittest


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
SOURCE = RUNTIME / "registry_registration_request.py"
sys.path.insert(0, str(RUNTIME))

import registry_registration_request as subject  # noqa: E402


class RegistryRegistrationRequestTests(unittest.TestCase):
    def test_exact_request_names_all_missing_records_without_allocating_ids(self) -> None:
        request = subject.artwork_1042_registration_request()
        self.assertIs(
            subject.validate_registry_registration_request(request),
            request,
        )
        self.assertEqual(
            subject.safe_registry_registration_request_summary(request),
            {
                "status": "WAITING_FOR_AUTHORIZED_REGISTRY_CREATE_EVENT",
                "artwork_id": "1042",
                "product_records_required": 1,
                "passport_records_required": 1,
                "sku_records_required": 6,
                "canonical_sizes": [
                    "28×35",
                    "35×44",
                    "44×55",
                    "55×70",
                    "80×100",
                    "100×120",
                ],
                "corporate_identifiers_required": 8,
                "corporate_identifiers_allocated": 0,
                "variant_codes_required": 6,
                "variant_codes_allocated": 0,
                "unresolved_authoritative_input_count": 15,
                "authorized_create_event_present": False,
                "registry_write_allowed": False,
                "decode_execution_allowed": False,
                "render_execution_allowed": False,
                "preview_execution_allowed": False,
                "wb_action_allowed": False,
                "release_execution_allowed": False,
                "push_allowed": False,
            },
        )
        rendered = repr(subject.safe_registry_registration_request_summary(request))
        self.assertNotIn("C:\\", rendered)
        self.assertNotIn("/Users/", rendered)

    def test_invented_identity_and_authority_mutations_fail_fixed(self) -> None:
        request = subject.artwork_1042_registration_request()
        first = request.requested_skus[0]
        object.__setattr__(first, "sku_id", "SKU-000001")
        with self.assertRaisesRegex(
            subject.RegistryRegistrationRequestError,
            "^RRR001_REQUEST_INVALID$",
        ):
            subject.validate_registry_registration_request(request)

        mutations = {
            "status": "READY",
            "artwork_id": "1043",
            "identifiers_allocated_count": 8,
            "authorized_create_event_present": True,
            "registry_write_allowed": True,
            "preview_execution_allowed": True,
            "_commitment_sha256": "f" * 64,
        }
        for field_name, hostile in mutations.items():
            with self.subTest(field_name=field_name):
                request = subject.artwork_1042_registration_request()
                object.__setattr__(request, field_name, hostile)
                with self.assertRaises(subject.RegistryRegistrationRequestError):
                    subject.validate_registry_registration_request(request)

    def test_copy_pickle_deleted_slots_and_hostile_values_fail_fixed(self) -> None:
        for operation in (
            lambda value: copy(value),
            lambda value: pickle.dumps(value),
        ):
            with self.assertRaises(subject.RegistryRegistrationRequestError):
                operation(subject.artwork_1042_registration_request())
        request = subject.artwork_1042_registration_request()
        object.__delattr__(request, "status")
        with self.assertRaises(subject.RegistryRegistrationRequestError):
            subject.validate_registry_registration_request(request)

        class Hostile:
            def __eq__(self, _other):
                raise RuntimeError("hostile equality")

        request = subject.artwork_1042_registration_request()
        object.__setattr__(request, "artwork_id", Hostile())
        with self.assertRaises(subject.RegistryRegistrationRequestError):
            subject.validate_registry_registration_request(request)

    def test_module_has_no_file_network_process_decode_render_or_registry_write(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8-sig"), filename=str(SOURCE))
        called = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        } | {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertFalse(
            called
            & {
                "open",
                "read_text",
                "read_bytes",
                "write_text",
                "write_bytes",
                "save",
                "run",
                "Popen",
                "urlopen",
                "socket",
                "load_rgb",
                "imread",
                "render",
            }
        )


if __name__ == "__main__":
    unittest.main()
