from __future__ import annotations

import ast
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import sys
import unittest


ROOT = Path(__file__).resolve().parents[2]
RUNTIME = ROOT / "generator" / "runtime"
SOURCE = RUNTIME / "remaining_14_marketplace_copy_authority.py"
sys.path.insert(0, str(RUNTIME))

import remaining_14_marketplace_copy_authority as authority  # noqa: E402


APPROVAL = json.loads(
    (ROOT / "pipeline" / "remaining_14_marketplace_copy_approval_v1.json")
    .read_text(encoding="utf-8")
)
CANDIDATE = json.loads(
    (ROOT / "pipeline" / "remaining_14_marketplace_copy_owner_review_v1.json")
    .read_text(encoding="utf-8")
)


def _product(artwork_id: str) -> dict[str, object]:
    articles = {
        size: f"КИ{artwork_id}({size.replace('×', 'х')})"
        for size in authority.SIZES
    }
    return {
        "artwork_id": artwork_id,
        "selected_size": "28×35",
        "size_variants": [
            {
                "size": size,
                "seller_article": article,
                "verified": True,
            }
            for size, article in articles.items()
        ],
        "slide06_status_by_seller_article": {
            article: f"Артикул продавца: {article}"
            for article in articles.values()
        },
        "material_claims_authorized": True,
        "package_contents_authorized": True,
        "canvas_feature_verified": True,
        "stretch_feature_verified": True,
        "print_feature_verified": True,
        "mounting_feature_verified": True,
    }


def _applied_product(plan: authority.Remaining14MarketplaceCopyPlan) -> dict[str, object]:
    names = dict(plan.marketplace_names)
    articles = dict(plan.seller_articles)
    return {
        **_product(plan.artwork_id),
        "hero_title": plan.hero_title,
        "hero_subtitle": plan.primary_title,
        "marketplace_name": names[plan.selected_size],
        "marketplace_names_by_size": names,
        "artwork_title": plan.primary_title,
        "alternative_title": plan.alternative_title,
        "main_category": plan.main_category,
        "exact_plot": plan.exact_plot,
        "wb_picture_value": plan.wb_picture_value,
        "seo_rooms": list(plan.rooms),
        "seo_group_a": list(plan.seo_group_a),
        "seo_group_c": list(plan.seo_group_c),
        "seo_group_d": list(plan.seo_group_d),
        "seo_description_template": plan.description_template,
        "seo_description": plan.description,
        "slide06_status_by_seller_article": {
            article: f"Артикул продавца: {article}"
            for article in articles.values()
        },
        "marketplace_copy_authorized": True,
        "marketplace_copy_working_version": "1",
        "remaining_14_marketplace_copy_authorized": True,
        "remaining_14_marketplace_copy_plan": (
            authority.serialize_remaining_14_marketplace_copy_plan(plan)
        ),
    }


class Remaining14MarketplaceCopyAuthorityTests(unittest.TestCase):
    def test_all_fourteen_exact_records_form_non_executable_plans(self) -> None:
        seen = []
        for artwork_id in authority.EXPECTED_ARTWORK_IDS:
            with self.subTest(artwork_id=artwork_id):
                plan = authority.prepare_remaining_14_marketplace_copy_plan(
                    APPROVAL,
                    CANDIDATE,
                    _product(artwork_id),
                )
                seen.append(plan.artwork_id)
                self.assertEqual(len(plan.seller_articles), 6)
                self.assertEqual(len(plan.marketplace_names), 6)
                self.assertLessEqual(
                    max(len(name) for _, name in plan.marketplace_names),
                    60,
                )
                self.assertFalse(plan.preview_execution_allowed)
                self.assertFalse(plan.render_execution_allowed)
                self.assertFalse(plan.wb_action_allowed)
                self.assertFalse(plan.release_execution_allowed)
                authority.validate_applied_remaining_14_marketplace_copy(
                    _applied_product(plan)
                )
        self.assertEqual(tuple(seen), authority.EXPECTED_ARTWORK_IDS)

    def test_cat_artworks_resolve_the_legacy_group_conflict(self) -> None:
        for artwork_id in ("518", "525"):
            plan = authority.prepare_remaining_14_marketplace_copy_plan(
                APPROVAL,
                CANDIDATE,
                _product(artwork_id),
            )
            self.assertEqual(plan.main_category, "Животные")
            self.assertEqual(plan.wb_picture_value, "животные")

    def test_approval_candidate_and_product_drift_fail_closed(self) -> None:
        hostile: list[tuple[dict, dict, dict]] = []
        approval = deepcopy(APPROVAL)
        approval["status"] = "DRAFT"
        hostile.append((approval, CANDIDATE, _product("518")))
        approval = deepcopy(APPROVAL)
        approval["authority"]["approved_candidate"]["sha256"] = "0" * 64
        hostile.append((approval, CANDIDATE, _product("518")))
        candidate = deepcopy(CANDIDATE)
        candidate["records"][0]["candidate_short_title"] = "Другое"
        hostile.append((APPROVAL, candidate, _product("518")))
        candidate = deepcopy(CANDIDATE)
        candidate["records"][0]["candidate_main_category"] = "Люди"
        hostile.append((APPROVAL, candidate, _product("518")))
        product = _product("518")
        product["size_variants"][0]["seller_article"] += " "
        hostile.append((APPROVAL, CANDIDATE, product))
        product = _product("518")
        product["material_claims_authorized"] = False
        hostile.append((APPROVAL, CANDIDATE, product))
        for approval_value, candidate_value, product_value in hostile:
            with self.assertRaises(
                authority.Remaining14MarketplaceCopyAuthorityError
            ):
                authority.prepare_remaining_14_marketplace_copy_plan(
                    approval_value,
                    candidate_value,
                    product_value,
                )

    def test_plan_or_applied_copy_mutation_fails_closed(self) -> None:
        plan = authority.prepare_remaining_14_marketplace_copy_plan(
            APPROVAL,
            CANDIDATE,
            _product("1048"),
        )
        serialized = authority.serialize_remaining_14_marketplace_copy_plan(plan)
        self.assertEqual(
            authority.deserialize_remaining_14_marketplace_copy_plan(serialized),
            plan,
        )
        with self.assertRaises(authority.Remaining14MarketplaceCopyAuthorityError):
            authority.validate_remaining_14_marketplace_copy_plan(
                replace(plan, primary_title="Другое")
            )
        applied = _applied_product(plan)
        for field, value in (
            ("hero_subtitle", "Другое"),
            ("marketplace_copy_authorized", False),
            ("seo_description", "Другое"),
        ):
            hostile = deepcopy(applied)
            hostile[field] = value
            with self.subTest(field=field):
                with self.assertRaises(
                    authority.Remaining14MarketplaceCopyAuthorityError
                ):
                    authority.validate_applied_remaining_14_marketplace_copy(hostile)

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
        self.assertTrue(
            imports <= {"__future__", "dataclasses", "hashlib", "json", "re"}
        )
        called_names = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        called_attributes = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        forbidden = {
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
            "render",
            "decode",
            "imread",
            "load_rgb",
            "load_rgb_bytes",
        }
        self.assertFalse(forbidden & called_names)
        self.assertFalse(forbidden & called_attributes)


if __name__ == "__main__":
    unittest.main()
