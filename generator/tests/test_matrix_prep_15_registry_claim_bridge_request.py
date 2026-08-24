from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "generator" / "runtime"
REQUEST = (
    ROOT / "pipeline" / "matrix_prep_15_registry_claim_bridge_request_v1.json"
)
_INSERTED_RUNTIME = str(RUNTIME) not in sys.path
if _INSERTED_RUNTIME:
    sys.path.insert(0, str(RUNTIME))
import runtime_bundle_entry  # noqa: E402
if _INSERTED_RUNTIME:
    sys.path.remove(str(RUNTIME))


class MatrixPrep15RegistryClaimBridgeRequestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        verified = runtime_bundle_entry.verify_binding(
            RUNTIME / "runtime_bundle.local.json"
        )
        initial = runtime_bundle_entry._assert_isolated_interpreter(verified)
        sys.path[:] = [str(RUNTIME), *initial, str(verified.application_site_root)]
        global authority, project_generator
        import matrix_prep_15_registry_claim_bridge_request as authority  # noqa: PLC0415
        import project_generator  # noqa: PLC0415

        cls.request = json.loads(REQUEST.read_text(encoding="utf-8"))
        cls.catalog = project_generator.load_product_catalog(
            RUNTIME / "product_data.local.json"
        )
        cls.project = json.loads(
            (RUNTIME / "project.base.json").read_text(encoding="utf-8")
        )
        cls.registry = project_generator.registry_records(ROOT, cls.project)

    def test_request_is_exact_and_inactive(self) -> None:
        request = authority.validate_request(self.request)
        self.assertEqual(len(request["artwork_ids"]), 14)
        self.assertFalse(request["authority"]["user_activation_authority_present"])
        self.assertTrue(all(value is False for value in request["scope"].values()))

    def test_all_fourteen_registry_chains_support_the_inactive_bridge(self) -> None:
        for artwork_id in authority.EXPECTED_PRODUCTS:
            with self.subTest(artwork_id=artwork_id):
                product = project_generator.product_for_artwork(
                    self.catalog,
                    artwork_id,
                    self.registry,
                )
                self.assertIsNot(product.get("material_claims_authorized"), True)
                candidate = authority.prepare_inactive_candidate(
                    self.request,
                    product,
                    self.registry,
                )
                self.assertTrue(
                    candidate["proposed_overlay"]["material_claims_authorized"]
                )
                self.assertFalse(candidate["individual_copy_authorized"])
                self.assertFalse(candidate["active_configuration_changed"])
                self.assertFalse(candidate["execution_authority_present"])

    def test_request_mutations_fail_closed(self) -> None:
        mutations = []
        activated = deepcopy(self.request)
        activated["authority"]["user_activation_authority_present"] = True
        mutations.append(activated)
        changed_claim = deepcopy(self.request)
        changed_claim["proposed_visible_claims"]["print_feature"] += "!"
        mutations.append(changed_claim)
        changed_scope = deepcopy(self.request)
        changed_scope["scope"]["render_executed"] = True
        mutations.append(changed_scope)
        for candidate in mutations:
            with self.subTest(candidate=candidate):
                with self.assertRaises(
                    authority.MatrixPrep15RegistryClaimBridgeRequestError
                ):
                    authority.validate_request(candidate)

    def test_registry_material_drift_fails_closed(self) -> None:
        product = project_generator.product_for_artwork(
            self.catalog,
            "1048",
            self.registry,
        )
        changed = deepcopy(self.registry)
        passport = next(
            row
            for row in changed["Product Passports"]
            if row.get("Passport ID") == "PASS-000003"
        )
        passport["Material"] = "changed"
        with self.assertRaises(
            authority.MatrixPrep15RegistryClaimBridgeRequestError
        ):
            authority.prepare_inactive_candidate(self.request, product, changed)


if __name__ == "__main__":
    unittest.main()
