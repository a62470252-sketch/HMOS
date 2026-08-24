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
SOURCE = RUNTIME / "size_slide_seller_article_authority.py"
APPROVAL = (
    ROOT
    / "pipeline"
    / "artwork_1042_five_size_slide_seller_articles_approval_v1.json"
)
sys.path.insert(0, str(RUNTIME))

import size_slide_seller_article_authority as authority  # noqa: E402


def _product() -> dict[str, object]:
    return {
        "artwork_id": "1042",
        "size_variants": [
            {
                "size": size,
                "seller_article": seller_article,
                "verified": True,
            }
            for size, seller_article in authority.EXPECTED_VARIANTS
        ],
    }


def _approval() -> dict[str, object]:
    return json.loads(APPROVAL.read_text(encoding="utf-8"))


class SizeSlideSellerArticleAuthorityTests(unittest.TestCase):
    def test_exact_five_bindings_produce_non_executable_plan(self) -> None:
        plan = authority.prepare_size_slide_seller_article_plan(
            _approval(),
            _product(),
            authority.EXPECTED_EXISTING_STATUS,
        )
        self.assertEqual(plan["status"], authority.PLAN_STATUS)
        self.assertEqual(len(plan["bindings"]), 5)
        self.assertEqual(len(plan["status_by_seller_article"]), 6)
        self.assertEqual(
            authority.safe_size_slide_seller_article_summary(plan),
            {
                "status": authority.PLAN_STATUS,
                "artwork_id": "1042",
                "new_binding_count": 5,
                "total_size_status_count": 6,
                "active_configuration_changed": True,
                "source_pixels_read": False,
                "preview_executed": False,
                "render_executed": False,
                "fast_workers_executed": False,
                "wb_action_executed": False,
                "release_executed": False,
                "publication_executed": False,
                "push_executed": False,
            },
        )

    def test_wrong_size_article_or_effect_fails_closed(self) -> None:
        hostile = []
        changed = _approval()
        changed["bindings"][0]["seller_article"] = "КИ1042(44х55)"
        hostile.append(changed)
        changed = _approval()
        changed["bindings"][1]["output_id"] = "06-35x44"
        hostile.append(changed)
        changed = _approval()
        changed["scope"]["render_executed"] = True
        hostile.append(changed)
        changed = _approval()
        changed["authority"]["approved_registry_sha256"] = "0" * 64
        hostile.append(changed)
        for candidate in hostile:
            with self.assertRaises(
                authority.SizeSlideSellerArticleAuthorityError
            ):
                authority.prepare_size_slide_seller_article_plan(
                    candidate,
                    _product(),
                    authority.EXPECTED_EXISTING_STATUS,
                )

    def test_product_or_existing_status_mismatch_fails_closed(self) -> None:
        product = _product()
        product["size_variants"][2]["seller_article"] = "КИ1042(55х70)"
        with self.assertRaises(authority.SizeSlideSellerArticleAuthorityError):
            authority.prepare_size_slide_seller_article_plan(
                _approval(),
                product,
                authority.EXPECTED_EXISTING_STATUS,
            )
        with self.assertRaises(authority.SizeSlideSellerArticleAuthorityError):
            authority.prepare_size_slide_seller_article_plan(
                _approval(),
                _product(),
                {
                    **authority.EXPECTED_EXISTING_STATUS,
                    "КИ1042(35х44)": "Артикул продавца: КИ1042(35х44)",
                },
            )

    def test_applied_map_or_commitment_mutation_fails_closed(self) -> None:
        product = _product()
        plan = authority.prepare_size_slide_seller_article_plan(
            _approval(),
            product,
            authority.EXPECTED_EXISTING_STATUS,
        )
        applied = {
            **product,
            "size_slide_seller_articles_authorized": True,
            "size_slide_seller_article_plan": plan,
            "slide06_status_by_seller_article": dict(
                plan["status_by_seller_article"]
            ),
        }
        authority.validate_applied_size_slide_seller_articles(applied)
        changed = copy.deepcopy(applied)
        changed["slide06_status_by_seller_article"]["КИ1042(35х44)"] = "x"
        with self.assertRaises(authority.SizeSlideSellerArticleAuthorityError):
            authority.validate_applied_size_slide_seller_articles(changed)
        changed = copy.deepcopy(applied)
        changed["size_slide_seller_article_plan"]["_commitment_sha256"] = "0" * 64
        with self.assertRaises(authority.SizeSlideSellerArticleAuthorityError):
            authority.validate_applied_size_slide_seller_articles(changed)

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
