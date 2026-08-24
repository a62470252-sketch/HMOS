from __future__ import annotations

import ast
import copy
import sys
import unittest
from pathlib import Path


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
sys.path.insert(0, str(RUNTIME))

import data_authority
import photobank_identity_policy as policy


SIZES = ((28, 35), (35, 44), (44, 55), (55, 70), (80, 100), (100, 120))


def product(artwork_id: str = "1042", seller_type: str = "КИ") -> dict:
    variants = [
        {
            "size": f"{width}×{height}",
            "source_size": f"{width}х{height}",
            "width_cm": width,
            "height_cm": height,
            "format": "VERTICAL",
            "seller_article": f"{seller_type}{artwork_id}({width}х{height})",
            "source": data_authority.BOUND_VARIANT_SOURCE,
            "verified": True,
            "release_allowed": False,
            "wb_article": None,
            "barcode": None,
        }
        for width, height in SIZES
    ]
    return {
        "artwork_id": artwork_id,
        "group_profile_id": "SYNTHETIC-PROFILE",
        "format": "VERTICAL",
        "artwork_format": "VERTICAL",
        "orientation": "Portrait",
        "available_sizes": [item["size"] for item in variants],
        "size_variants": variants,
        "selected_size": variants[0]["size"],
        "seller_article": variants[0]["seller_article"],
        "wb_article": None,
        "barcode": None,
        "binding_contract": dict(data_authority.EXPECTED_BINDING_CONTRACT),
        "binding_verified": True,
        "release_execution_allowed": False,
    }


class PhotobankIdentityPolicyTests(unittest.TestCase):
    def test_full_key_is_seller_type_family_and_number(self):
        identity = policy.catalog_artwork_identity(product(), artwork_id="1042")
        self.assertEqual(identity.seller_type, "КИ")
        self.assertEqual(identity.family, "RECT")
        self.assertEqual(identity.artwork_number, "1042")
        self.assertEqual(identity.full_key, "КИ|RECT|1042")
        self.assertEqual(len(identity.seller_articles), 6)

    def test_search_priority_is_exact_and_has_two_tiers(self):
        self.assertEqual(
            policy.photobank_search_priority(),
            (
                ("РЕДАКТИРОВАННЫЕ",),
                ("НЕРЕДАКТИРОВАННЫЕ",),
            ),
        )
        self.assertEqual(
            policy.ACTIVE_SEARCH_FOLDERS,
            ("РЕДАКТИРОВАННЫЕ", "НЕРЕДАКТИРОВАННЫЕ"),
        )
        for folder in policy.HISTORICAL_PRIMARY_PHOTOBANK_FOLDERS_V1:
            self.assertNotIn(folder, policy.ACTIVE_SEARCH_FOLDERS)

    def test_changed_type_number_or_size_spelling_fails_closed(self):
        hostile_values = []
        changed_type = product()
        changed_type["size_variants"][3]["seller_article"] = "КИД1042(55х70)"
        hostile_values.append(changed_type)
        changed_number = product()
        changed_number["size_variants"][2]["seller_article"] = "КИ1043(44х55)"
        hostile_values.append(changed_number)
        changed_x = product()
        changed_x["size_variants"][1]["seller_article"] = "КИ1042(35×44)"
        hostile_values.append(changed_x)
        for value in hostile_values:
            with self.assertRaises(policy.PhotobankIdentityPolicyError):
                policy.catalog_artwork_identity(value, artwork_id="1042")

    def test_missing_or_hostile_artwork_number_fails_fixed(self):
        for hostile in (None, 1042, True, "", "01042", "1042 ", object()):
            with self.assertRaisesRegex(
                policy.PhotobankIdentityPolicyError,
                "^PIP001_IDENTITY_INVALID$",
            ):
                policy.catalog_artwork_identity(product(), artwork_id=hostile)

    def test_module_has_no_file_network_process_or_decode_surface(self):
        source = (RUNTIME / "photobank_identity_policy.py").read_text(
            encoding="utf-8"
        )
        tree = ast.parse(source)
        imports = {
            alias.name.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        imports.update(
            node.module.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module
        )
        self.assertTrue(
            imports.isdisjoint({"os", "pathlib", "socket", "subprocess", "PIL", "cv2"})
        )
        forbidden = {"open", "read_bytes", "write_bytes", "run", "render", "decode"}
        called = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        called.update(
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        )
        self.assertFalse(forbidden & called)


if __name__ == "__main__":
    unittest.main()
