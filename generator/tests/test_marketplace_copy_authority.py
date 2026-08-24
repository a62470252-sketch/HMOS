from __future__ import annotations

import ast
from dataclasses import replace
from pathlib import Path
import sys
import unittest


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
SOURCE = RUNTIME / "marketplace_copy_authority.py"
sys.path.insert(0, str(RUNTIME))

import marketplace_copy_authority as authority  # noqa: E402


CANDIDATE_SHA256 = "7aec87b460e6b8ddeef8e12a07b1b8fbb123db06d1eaad32993feffa6839e858"
DECISION_SHA256 = authority.EXPECTED_DECISION_SHA256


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
            "slide06_status": f"Артикул продавца: {seller_article}",
        },
        "authority": {
            "user_confirmed": True,
            "candidate_sha256": CANDIDATE_SHA256,
            "decision_sha256": DECISION_SHA256,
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


class MarketplaceCopyAuthorityTests(unittest.TestCase):
    def test_exact_approved_copy_produces_only_a_non_executable_plan(self) -> None:
        plan = authority.prepare_marketplace_copy_plan(_approval(), _product())
        self.assertEqual(plan.status, authority.PLAN_STATUS)
        self.assertEqual(plan.seller_article, "КИ1042(28х35)")
        self.assertEqual(plan.wb_picture_value, "города и страны")
        self.assertEqual(len(plan.marketplace_name), 51)
        self.assertEqual(len(plan.feature_labels), 4)
        summary = authority.safe_marketplace_copy_summary(plan)
        self.assertEqual(
            summary,
            {
                "status": authority.PLAN_STATUS,
                "artwork_id": "1042",
                "selected_size": "28×35",
                "seller_article_verified": True,
                "marketplace_name_length": 51,
                "wb_picture_value_verified": True,
                "verified_feature_count": 4,
                "active_configuration_changed": False,
                "preview_execution_allowed": False,
                "render_execution_allowed": False,
                "wb_action_allowed": False,
                "release_execution_allowed": False,
                "publication_allowed": False,
                "push_allowed": False,
            },
        )

    def test_candidate_or_missing_user_confirmation_fails_closed(self) -> None:
        for field, value in (
            ("status", "USER_APPROVAL_REQUIRED_NO_ACTIVE_CHANGE"),
            ("status", "ACCEPTED"),
        ):
            candidate = _approval()
            candidate[field] = value
            with self.subTest(status=value):
                with self.assertRaises(authority.MarketplaceCopyAuthorityError):
                    authority.prepare_marketplace_copy_plan(candidate, _product())
        candidate = _approval()
        candidate["authority"]["user_confirmed"] = False
        with self.assertRaises(authority.MarketplaceCopyAuthorityError):
            authority.prepare_marketplace_copy_plan(candidate, _product())

    def test_identity_copy_and_material_mutations_fail_closed(self) -> None:
        hostile: list[tuple[str, dict[str, object], dict[str, object]]] = []
        for field, value in (
            ("seller_article", "КИ1042(35х44)"),
            ("selected_size", "35×44"),
            ("artwork_id", "1043"),
        ):
            candidate = _approval()
            candidate[field] = value
            hostile.append((field, candidate, _product()))
        for field, value in (
            ("marketplace_name", "Название уточняется"),
            ("marketplace_name", "x" * 61),
            ("wb_picture_value", "город"),
            ("gift_title", "Лучший подарок"),
            ("slide06_status", "Артикул WB: 1"),
        ):
            candidate = _approval()
            candidate["copy"][field] = value
            hostile.append((field, candidate, _product()))
        for field in (
            "material_claims_authorized",
            "canvas_feature_verified",
            "stretch_feature_verified",
            "print_feature_verified",
            "mounting_feature_verified",
        ):
            product = _product()
            product[field] = False
            hostile.append((field, _approval(), product))
        product = _product()
        product["size_variants"][0]["verified"] = False
        hostile.append(("variant_verified", _approval(), product))
        for name, candidate, product in hostile:
            with self.subTest(name=name):
                with self.assertRaises(authority.MarketplaceCopyAuthorityError):
                    authority.prepare_marketplace_copy_plan(candidate, product)

    def test_plan_commitment_and_effect_flags_are_fail_closed(self) -> None:
        plan = authority.prepare_marketplace_copy_plan(_approval(), _product())
        serialized = authority.serialize_marketplace_copy_plan(plan)
        self.assertEqual(
            authority.deserialize_marketplace_copy_plan(serialized),
            plan,
        )
        for field, value in (
            ("hero_subtitle", "Другое"),
            ("active_configuration_changed", True),
            ("preview_execution_allowed", True),
            ("render_execution_allowed", True),
            ("wb_action_allowed", True),
            ("release_execution_allowed", True),
            ("publication_allowed", True),
            ("push_allowed", True),
            ("_commitment_sha256", "0" * 64),
        ):
            with self.subTest(field=field):
                with self.assertRaises(authority.MarketplaceCopyAuthorityError):
                    authority.validate_marketplace_copy_plan(replace(plan, **{field: value}))
        serialized["hero_subtitle"] = "Другое"
        with self.assertRaises(authority.MarketplaceCopyAuthorityError):
            authority.deserialize_marketplace_copy_plan(serialized)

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
        self.assertTrue(imports <= {"__future__", "dataclasses", "hashlib", "json", "re"})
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
            "open", "read_text", "read_bytes", "write_text", "write_bytes", "mkdir",
            "unlink", "run", "Popen", "urlopen", "render", "decode", "imread",
            "load_rgb", "load_rgb_bytes",
        }
        self.assertFalse(forbidden & called_names)
        self.assertFalse(forbidden & called_attributes)


if __name__ == "__main__":
    unittest.main()
