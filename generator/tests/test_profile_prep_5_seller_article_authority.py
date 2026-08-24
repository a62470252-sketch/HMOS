from __future__ import annotations

import ast
import copy
import json
from pathlib import Path
import sys
import unittest


GENERATOR = Path(__file__).resolve().parents[1]
ROOT = GENERATOR.parent
RUNTIME = GENERATOR / "runtime"
SOURCE = RUNTIME / "profile_prep_5_seller_article_authority.py"
APPROVAL = ROOT / "pipeline" / "profile_prep_5_seller_articles_approval_v1.json"
sys.path.insert(0, str(RUNTIME))

import profile_prep_5_seller_article_authority as authority  # noqa: E402


def _approval() -> dict[str, object]:
    return json.loads(APPROVAL.read_text(encoding="utf-8"))


def _product(artwork_id: str) -> dict[str, object]:
    product_id, passport_id, variants = authority.EXPECTED_PRODUCTS[artwork_id]
    return {
        "artwork_id": artwork_id,
        "product_id": product_id,
        "passport_id": passport_id,
        "size_variants": [
            {
                "size": size,
                "seller_article": seller_article,
                "sku_id": sku_id,
                "variant_code": variant_code,
                "verified": True,
            }
            for (size, _slug), (seller_article, sku_id, variant_code) in zip(
                authority.EXPECTED_SIZES,
                variants,
                strict=True,
            )
        ],
    }


class ProfilePrep5SellerArticleAuthorityTests(unittest.TestCase):
    def test_exact_24_bindings_produce_four_closed_plans(self) -> None:
        plans = [
            authority.prepare_profile_prep_5_seller_article_plan(
                _approval(),
                _product(artwork_id),
            )
            for artwork_id in authority.EXPECTED_ARTWORK_IDS
        ]
        self.assertEqual(
            authority.safe_profile_prep_5_seller_article_summary(plans)[
                "binding_count"
            ],
            24,
        )
        self.assertTrue(all(len(plan["bindings"]) == 6 for plan in plans))
        self.assertTrue(
            all(len(plan["status_by_seller_article"]) == 6 for plan in plans)
        )

    def test_wrong_article_identity_or_effect_fails_closed(self) -> None:
        candidates = []
        changed = _approval()
        changed["bindings"][0]["seller_article"] = "КИ1048(35х44)"
        candidates.append(changed)
        changed = _approval()
        changed["bindings"][6]["artwork_id"] = "1048"
        candidates.append(changed)
        changed = _approval()
        changed["scope"]["render_executed"] = True
        candidates.append(changed)
        changed = _approval()
        changed["authority"]["decision_sha256"] = "0" * 64
        candidates.append(changed)
        for candidate in candidates:
            with self.assertRaises(
                authority.ProfilePrep5SellerArticleAuthorityError
            ):
                authority.prepare_profile_prep_5_seller_article_plan(
                    candidate,
                    _product("1048"),
                )

    def test_product_registry_identity_mismatch_fails_closed(self) -> None:
        product = _product("1048")
        product["size_variants"][2]["sku_id"] = "SKU-000010"
        with self.assertRaises(authority.ProfilePrep5SellerArticleAuthorityError):
            authority.prepare_profile_prep_5_seller_article_plan(
                _approval(),
                product,
            )

    def test_applied_plan_mutation_fails_closed(self) -> None:
        product = _product("1047")
        plan = authority.prepare_profile_prep_5_seller_article_plan(
            _approval(),
            product,
        )
        applied = {
            **product,
            "profile_prep_5_seller_articles_authorized": True,
            "profile_prep_5_seller_article_plan": plan,
            "slide06_status_by_seller_article": dict(
                plan["status_by_seller_article"]
            ),
        }
        authority.validate_applied_profile_prep_5_seller_articles(applied)
        changed = copy.deepcopy(applied)
        changed["slide06_status_by_seller_article"]["КИ1047(28х35)"] = "x"
        with self.assertRaises(authority.ProfilePrep5SellerArticleAuthorityError):
            authority.validate_applied_profile_prep_5_seller_articles(changed)

    def test_module_has_no_io_decode_render_network_or_process_calls(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"), filename=str(SOURCE))
        imports = {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        imports.update(
            node.module or ""
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
        )
        self.assertTrue(imports <= {"__future__", "hashlib", "json"})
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
                "mkdir",
                "unlink",
                "run",
                "Popen",
                "urlopen",
                "load_rgb",
                "imread",
                "render",
            }
        )


if __name__ == "__main__":
    unittest.main()
