from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "generator" / "runtime"
_INSERTED_RUNTIME = str(RUNTIME) not in sys.path
if _INSERTED_RUNTIME:
    sys.path.insert(0, str(RUNTIME))
import runtime_bundle_entry  # noqa: E402
if _INSERTED_RUNTIME:
    sys.path.remove(str(RUNTIME))


class MatrixPrep15NoRenderActivationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        verified = runtime_bundle_entry.verify_binding(
            RUNTIME / "runtime_bundle.local.json"
        )
        initial = runtime_bundle_entry._assert_isolated_interpreter(verified)
        sys.path[:] = [str(RUNTIME), *initial, str(verified.application_site_root)]
        global authority, project_generator
        import matrix_prep_15_no_render_activation_authority as authority  # noqa: PLC0415
        import project_generator  # noqa: PLC0415

        cls.catalog = project_generator.load_product_catalog(
            RUNTIME / "product_data.local.json"
        )
        cls.project = json.loads(
            (RUNTIME / "project.base.json").read_text(encoding="utf-8")
        )
        cls.registry = project_generator.registry_records(ROOT, cls.project)
        cls.marketplace = project_generator.load_marketplace_copy_approval(ROOT)
        cls.size_1042 = (
            project_generator.load_size_slide_seller_article_approval(ROOT)
        )
        cls.profile_5 = (
            project_generator.load_profile_prep_5_seller_article_approval(ROOT)
        )
        cls.activation = (
            project_generator.load_matrix_prep_15_no_render_activation(ROOT)
        )
        cls.remaining_14_copy = (
            project_generator.load_remaining_14_marketplace_copy_authority(ROOT)
        )

    def _product(self, artwork_id: str, registry: dict | None = None) -> dict:
        return project_generator.product_for_artwork(
            self.catalog,
            artwork_id,
            self.registry if registry is None else registry,
            self.marketplace,
            self.size_1042,
            self.profile_5,
            self.activation,
            self.remaining_14_copy,
        )

    def test_exact_user_confirmed_activation_bundle_passes(self) -> None:
        approval = authority.validate_approval(
            self.activation["approval"],
            self.activation["seller_request"],
            self.activation["claim_request"],
        )
        self.assertEqual(approval["status"], "USER_CONFIRMED")
        self.assertFalse(approval["scope"]["matrix_prep_15_execution_authorized"])
        self.assertTrue(approval["scope"]["active_configuration_change_authorized"])

    def test_all_fifteen_have_exact_six_size_article_lines(self) -> None:
        total = 0
        for artwork_id in project_generator.MATRIX_PREP_15_ARTWORK_IDS:
            with self.subTest(artwork_id=artwork_id):
                product = self._product(artwork_id)
                status = product.get("slide06_status_by_seller_article")
                self.assertIs(type(status), dict)
                self.assertEqual(len(status), 6)
                expected_articles = {
                    variant["seller_article"]
                    for variant in product["size_variants"]
                }
                self.assertEqual(set(status), expected_articles)
                self.assertEqual(
                    status,
                    {
                        article: f"Артикул продавца: {article}"
                        for article in expected_articles
                    },
                )
                total += len(status)
        self.assertEqual(total, 90)

    def test_fourteen_common_claims_and_existing_thirty_bindings_are_preserved(self) -> None:
        claim_count = 0
        package_count = 0
        marketplace_copy_count = 0
        for artwork_id in project_generator.MATRIX_PREP_15_ARTWORK_IDS:
            product = self._product(artwork_id)
            claim_count += int(product.get("material_claims_authorized") is True)
            package_count += int(product.get("package_contents_authorized") is True)
            marketplace_copy_count += int(
                product.get("marketplace_copy_authorized") is True
            )
            if product.get("marketplace_copy_authorized") is True:
                project_generator.validate_applied_marketplace_copy(product)
            if artwork_id == "1042":
                self.assertTrue(product["size_slide_seller_articles_authorized"])
            elif artwork_id in authority.EXPECTED_CLAIM_ACTIVATION["artwork_ids"]:
                project_generator.validate_applied_matrix_prep_15_no_render_activation(
                    product
                )
                self.assertTrue(product["matrix_prep_15_registry_claims_authorized"])
                self.assertTrue(product["marketplace_copy_authorized"])
                self.assertTrue(
                    product["remaining_14_marketplace_copy_authorized"]
                )
            if artwork_id in ("1048", "1047", "1050", "1043"):
                project_generator.validate_applied_profile_prep_5_seller_articles(
                    product
                )
                self.assertTrue(product["profile_prep_5_seller_articles_authorized"])
            if artwork_id in authority.EXPECTED_SELLER_ACTIVATION["artwork_ids"]:
                self.assertTrue(product["matrix_prep_15_seller_articles_authorized"])
        self.assertEqual(claim_count, 15)
        self.assertEqual(package_count, 15)
        self.assertEqual(marketplace_copy_count, 15)

    def test_authority_and_registry_drift_fail_closed(self) -> None:
        changed_approval = deepcopy(self.activation["approval"])
        changed_approval["scope"]["render_executed"] = True
        with self.assertRaises(
            authority.MatrixPrep15NoRenderActivationAuthorityError
        ):
            authority.validate_approval(
                changed_approval,
                self.activation["seller_request"],
                self.activation["claim_request"],
            )

        changed_request = deepcopy(self.activation["seller_request"])
        changed_request["bindings"][0]["seller_article"] += " "
        with self.assertRaises(
            authority.MatrixPrep15NoRenderActivationAuthorityError
        ):
            authority.validate_approval(
                self.activation["approval"],
                changed_request,
                self.activation["claim_request"],
            )

        changed_registry = deepcopy(self.registry)
        passport = next(
            row
            for row in changed_registry["Product Passports"]
            if row.get("Passport ID") == "PASS-000003"
        )
        passport["Material"] = "changed"
        with self.assertRaises(Exception):
            self._product("1048", changed_registry)


if __name__ == "__main__":
    unittest.main()
