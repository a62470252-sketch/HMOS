from __future__ import annotations

import ast
import copy
from pathlib import Path
import sys
import unittest


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
SOURCE = RUNTIME / "project_generator.py"
sys.path.insert(0, str(RUNTIME))

import marketplace_copy_authority as authority  # noqa: E402
import runtime_config  # noqa: E402


def _functions() -> dict[str, object]:
    tree = ast.parse(SOURCE.read_text(encoding="utf-8-sig"), filename=str(SOURCE))
    names = {
        "expand_project_for_product",
        "apply_marketplace_copy_approval",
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
        "marketplace_copy_authority": authority,
        "runtime_config": runtime_config,
        "_size_slug": lambda value: str(value).replace("×", "x"),
    }
    exec(compile(ast.fix_missing_locations(module), str(SOURCE), "exec"), namespace)
    return namespace


def _product() -> dict[str, object]:
    sizes = ("28×35", "35×44", "44×55", "55×70", "80×100", "100×120")
    return {
        "artwork_id": "1042",
        "selected_size": "28×35",
        "size_variants": [
            {
                "size": size,
                "seller_article": f"КИ1042({size.replace('×', 'х')})",
                "verified": True,
            }
            for size in sizes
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


def _approval() -> dict[str, object]:
    seller_article = "КИ1042(28х35)"
    return {
        "schema": authority.SCHEMA,
        "version": authority.VERSION,
        "status": authority.STATUS,
        "artwork_id": "1042",
        "selected_size": "28×35",
        "seller_article": seller_article,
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
            "slide06_status": "Артикул продавца: КИ1042(28х35)",
        },
        "authority": {
            "user_confirmed": True,
            "candidate_sha256": authority.EXPECTED_CANDIDATE_SHA256,
            "decision_sha256": authority.EXPECTED_DECISION_SHA256,
            "wb_picture_dictionary_sha256": authority.WB_PICTURE_DICTIONARY_SHA256,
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


class MarketplaceCopyApplicationTests(unittest.TestCase):
    def test_exact_copy_applies_and_only_selected_size_gets_seller_article(self) -> None:
        functions = _functions()
        product = functions["apply_marketplace_copy_approval"](
            _product(),
            _approval(),
        )
        functions["validate_applied_marketplace_copy"](product)
        project = {
            "slides": [
                {
                    "id": "06",
                    "name": "Size",
                    "renderer": "sizes_hmos",
                    "adaptive_glass_rects": [],
                }
            ]
        }
        expanded = functions["expand_project_for_product"](project, product)
        statuses = {
            slide["render_id"]: slide.get("approved_seller_article_status")
            for slide in expanded["slides"]
        }
        self.assertEqual(len(statuses), 6)
        self.assertEqual(
            statuses["06-28x35"],
            "Артикул продавца: КИ1042(28х35)",
        )
        self.assertTrue(
            all(
                value is None
                for key, value in statuses.items()
                if key != "06-28x35"
            )
        )

    def test_mutated_applied_copy_fails_point_of_use(self) -> None:
        functions = _functions()
        product = functions["apply_marketplace_copy_approval"](
            _product(),
            _approval(),
        )
        for field, value in (
            ("hero_subtitle", "Другая улица"),
            ("marketplace_copy_authorized", False),
            ("mounting_feature_verified", False),
        ):
            hostile = copy.deepcopy(product)
            hostile[field] = value
            with self.subTest(field=field):
                with self.assertRaises(runtime_config.ConfigurationError):
                    functions["validate_applied_marketplace_copy"](hostile)


if __name__ == "__main__":
    unittest.main()
