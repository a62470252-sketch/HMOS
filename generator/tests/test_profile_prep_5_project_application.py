from __future__ import annotations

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


class ProfilePrep5ProjectApplicationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        verified = runtime_bundle_entry.verify_binding(
            RUNTIME / "runtime_bundle.local.json"
        )
        initial = runtime_bundle_entry._assert_isolated_interpreter(verified)
        sys.path[:] = [str(RUNTIME), *initial, str(verified.application_site_root)]
        global project_generator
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
        cls.profile = (
            project_generator.load_profile_prep_5_seller_article_approval(ROOT)
        )

    def _product(self, artwork_id: str) -> dict:
        return project_generator.product_for_artwork(
            self.catalog,
            artwork_id,
            self.registry,
            self.marketplace,
            self.size_1042,
            self.profile,
        )

    def test_four_new_artworks_have_exact_six_size_article_bindings(self) -> None:
        for artwork_id in ("1048", "1047", "1050", "1043"):
            with self.subTest(artwork_id=artwork_id):
                product = self._product(artwork_id)
                project_generator.validate_applied_profile_prep_5_seller_articles(
                    product
                )
                self.assertEqual(
                    product["slide06_status_by_seller_article"],
                    {
                        article: f"Артикул продавца: {article}"
                        for article in (
                            f"КИ{artwork_id}(28х35)",
                            f"КИ{artwork_id}(35х44)",
                            f"КИ{artwork_id}(44х55)",
                            f"КИ{artwork_id}(55х70)",
                            f"КИ{artwork_id}(80х100)",
                            f"КИ{artwork_id}(100х120)",
                        )
                    },
                )

    def test_existing_1042_bindings_remain_exact(self) -> None:
        product = self._product("1042")
        project_generator.validate_applied_marketplace_copy(product)
        self.assertEqual(
            product["slide06_status_by_seller_article"],
            {
                article: f"Артикул продавца: {article}"
                for article in (
                    "КИ1042(28х35)",
                    "КИ1042(35х44)",
                    "КИ1042(44х55)",
                    "КИ1042(55х70)",
                    "КИ1042(80х100)",
                    "КИ1042(100х120)",
                )
            },
        )

    def test_profile_scope_is_exactly_four_new_artworks(self) -> None:
        self.assertEqual(
            self.profile["artwork_ids"],
            ["1048", "1047", "1050", "1043"],
        )


if __name__ == "__main__":
    unittest.main()
