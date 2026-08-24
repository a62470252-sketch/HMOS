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
SOURCE = RUNTIME / "project_generator.py"
APPROVAL = (
    ROOT
    / "pipeline"
    / "artwork_1042_five_size_slide_seller_articles_approval_v1.json"
)
sys.path.insert(0, str(RUNTIME))

import marketplace_copy_authority  # noqa: E402
import runtime_config  # noqa: E402
import size_slide_seller_article_authority  # noqa: E402


def _functions() -> dict[str, object]:
    tree = ast.parse(SOURCE.read_text(encoding="utf-8-sig"), filename=str(SOURCE))
    names = {
        "expand_project_for_product",
        "apply_marketplace_copy_approval",
        "apply_size_slide_seller_article_approval",
        "validate_applied_size_slide_seller_articles",
        "validate_applied_marketplace_copy",
    }
    module = ast.Module(
        body=[
            node
            for node in tree.body
            if isinstance(node, ast.FunctionDef) and node.name in names
        ],
        type_ignores=[],
    )
    namespace: dict[str, object] = {
        "copy": copy,
        "marketplace_copy_authority": marketplace_copy_authority,
        "runtime_config": runtime_config,
        "size_slide_seller_article_authority": (
            size_slide_seller_article_authority
        ),
        "_size_slug": lambda value: str(value).replace("×", "x"),
    }
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace


def _product() -> dict[str, object]:
    return {
        "artwork_id": "1042",
        "selected_size": "28×35",
        "size_variants": [
            {
                "size": size,
                "seller_article": seller_article,
                "verified": True,
            }
            for size, seller_article in (
                size_slide_seller_article_authority.EXPECTED_VARIANTS
            )
        ],
        "material_claims_authorized": True,
        "canvas_feature": "Холст на подрамнике",
        "canvas_feature_verified": True,
        "stretch_feature": "Галерейная натяжка",
        "stretch_feature_verified": True,
        "print_feature": "Цифровая печать",
        "print_feature_verified": True,
        "mounting_feature": "Крепление в комплекте",
        "mounting_feature_verified": True,
    }


def _marketplace_approval() -> dict[str, object]:
    article = "КИ1042(28х35)"
    return {
        "schema": marketplace_copy_authority.SCHEMA,
        "version": marketplace_copy_authority.VERSION,
        "status": marketplace_copy_authority.STATUS,
        "artwork_id": "1042",
        "selected_size": "28×35",
        "seller_article": article,
        "copy": {
            "hero_title": "Интерьерная картина",
            "hero_subtitle": "Городская улица",
            "marketplace_name": "Картина на стену Городская улица на холсте 28×35 см",
            "wb_picture_value": "города и страны",
            "feature_labels": [
                "Холст на подрамнике",
                "Галерейная натяжка",
                "Цифровая печать",
                "Крепление в комплекте",
            ],
            "gift_title": "Подарок",
            "slide06_status": f"Артикул продавца: {article}",
        },
        "authority": {
            "user_confirmed": True,
            "candidate_sha256": marketplace_copy_authority.EXPECTED_CANDIDATE_SHA256,
            "decision_sha256": marketplace_copy_authority.EXPECTED_DECISION_SHA256,
            "wb_picture_dictionary_sha256": (
                marketplace_copy_authority.WB_PICTURE_DICTIONARY_SHA256
            ),
        },
        "scope": {
            "active_configuration_changed": False,
            "preview_execution_allowed": False,
            "render_execution_allowed": False,
            "fast_workers_allowed": False,
            "wb_action_allowed": False,
            "release_execution_allowed": False,
            "publication_allowed": False,
            "push_allowed": False,
        },
    }


class SizeSlideSellerArticleApplicationTests(unittest.TestCase):
    def test_each_expanded_size_receives_only_its_exact_article(self) -> None:
        functions = _functions()
        product = functions["apply_marketplace_copy_approval"](
            _product(),
            _marketplace_approval(),
        )
        product = functions["apply_size_slide_seller_article_approval"](
            product,
            json.loads(APPROVAL.read_text(encoding="utf-8")),
        )
        functions["validate_applied_marketplace_copy"](product)
        expanded = functions["expand_project_for_product"](
            {
                "slides": [
                    {
                        "id": "06",
                        "name": "Size",
                        "renderer": "sizes_hmos",
                        "adaptive_glass_rects": [],
                    }
                ]
            },
            product,
        )
        actual = {
            slide["render_id"]: slide.get("approved_seller_article_status")
            for slide in expanded["slides"]
        }
        expected = {
            f"06-{size.replace('×', 'x')}": f"Артикул продавца: {article}"
            for size, article in (
                size_slide_seller_article_authority.EXPECTED_VARIANTS
            )
        }
        self.assertEqual(actual, expected)

    def test_cross_size_or_extra_article_fails_point_of_use(self) -> None:
        functions = _functions()
        product = functions["apply_marketplace_copy_approval"](
            _product(),
            _marketplace_approval(),
        )
        product = functions["apply_size_slide_seller_article_approval"](
            product,
            json.loads(APPROVAL.read_text(encoding="utf-8")),
        )
        for article, value in (
            ("КИ1042(35х44)", "Артикул продавца: КИ1042(44х55)"),
            ("КИ1042(999х999)", "Артикул продавца: КИ1042(999х999)"),
        ):
            hostile = copy.deepcopy(product)
            hostile["slide06_status_by_seller_article"][article] = value
            with self.subTest(article=article):
                with self.assertRaises(runtime_config.ConfigurationError):
                    functions["validate_applied_marketplace_copy"](hostile)


if __name__ == "__main__":
    unittest.main()
