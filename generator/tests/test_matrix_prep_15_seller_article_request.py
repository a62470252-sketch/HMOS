from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "generator" / "runtime"
REQUEST = ROOT / "pipeline" / "matrix_prep_15_seller_articles_request_v1.json"
_INSERTED_RUNTIME = str(RUNTIME) not in sys.path
if _INSERTED_RUNTIME:
    sys.path.insert(0, str(RUNTIME))
import runtime_bundle_entry  # noqa: E402
if _INSERTED_RUNTIME:
    sys.path.remove(str(RUNTIME))


class MatrixPrep15SellerArticleRequestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        verified = runtime_bundle_entry.verify_binding(
            RUNTIME / "runtime_bundle.local.json"
        )
        initial = runtime_bundle_entry._assert_isolated_interpreter(verified)
        sys.path[:] = [str(RUNTIME), *initial, str(verified.application_site_root)]
        global authority, project_generator
        import matrix_prep_15_seller_article_request as authority  # noqa: PLC0415
        import project_generator  # noqa: PLC0415

        cls.request = json.loads(REQUEST.read_text(encoding="utf-8"))
        cls.catalog = project_generator.load_product_catalog(
            RUNTIME / "product_data.local.json"
        )
        cls.project = json.loads(
            (RUNTIME / "project.base.json").read_text(encoding="utf-8")
        )
        cls.registry = project_generator.registry_records(ROOT, cls.project)

    def test_exact_request_is_inactive_and_has_sixty_bindings(self) -> None:
        request = authority.validate_request(self.request)
        self.assertEqual(request["binding_count"], 60)
        self.assertEqual(len(request["bindings"]), 60)
        self.assertFalse(request["authority"]["user_activation_authority_present"])
        self.assertTrue(all(value is False for value in request["scope"].values()))

    def test_all_ten_current_products_match_exact_registry_bound_variants(self) -> None:
        for artwork_id in authority.EXPECTED_ARTWORK_IDS:
            with self.subTest(artwork_id=artwork_id):
                product = project_generator.product_for_artwork(
                    self.catalog,
                    artwork_id,
                    self.registry,
                )
                self.assertNotIn("slide06_status_by_seller_article", product)
                plan = authority.prepare_inactive_candidate(self.request, product)
                self.assertEqual(len(plan["bindings"]), 6)
                self.assertFalse(plan["active_configuration_changed"])
                self.assertFalse(plan["execution_authority_present"])
                self.assertRegex(plan["commitment_sha256"], r"^[0-9a-f]{64}$")

    def test_every_binding_is_unique_and_size_exact(self) -> None:
        bindings = authority.validate_request(self.request)["bindings"]
        self.assertEqual(len({row["sku_id"] for row in bindings}), 60)
        self.assertEqual(len({row["seller_article"] for row in bindings}), 60)
        self.assertEqual(len({(row["artwork_id"], row["output_id"]) for row in bindings}), 60)

    def test_mutations_fail_closed(self) -> None:
        mutations = []
        changed_article = deepcopy(self.request)
        changed_article["bindings"][0]["seller_article"] += " "
        mutations.append(changed_article)
        activated = deepcopy(self.request)
        activated["authority"]["user_activation_authority_present"] = True
        mutations.append(activated)
        changed_scope = deepcopy(self.request)
        changed_scope["scope"]["active_configuration_changed"] = True
        mutations.append(changed_scope)
        changed_order = deepcopy(self.request)
        changed_order["artwork_ids"] = list(reversed(changed_order["artwork_ids"]))
        mutations.append(changed_order)
        for candidate in mutations:
            with self.subTest(candidate=candidate):
                with self.assertRaises(
                    authority.MatrixPrep15SellerArticleRequestError
                ):
                    authority.validate_request(candidate)


if __name__ == "__main__":
    unittest.main()
