from __future__ import annotations

import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
VERIFIER_PATH = ROOT / "pipeline" / "verify_unregistered_14_registry_preparation_v1.py"
REQUEST_PATH = ROOT / "pipeline" / "unregistered_14_registry_preparation_v1.json"


def _load_verifier():
    spec = importlib.util.spec_from_file_location("verify_unregistered_14_registry_preparation_v1", VERIFIER_PATH)
    if spec is None or spec.loader is None:
        raise RuntimeError("verifier could not be loaded")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class Unregistered14RegistryPreparationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.verifier = _load_verifier()
        cls.request = json.loads(REQUEST_PATH.read_text(encoding="utf-8"))

    def _write_request(self, payload: dict[str, object]) -> Path:
        temp = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".json", delete=False)
        with temp:
            json.dump(payload, temp, ensure_ascii=False, indent=2)
        self.addCleanup(Path(temp.name).unlink, missing_ok=True)
        return Path(temp.name)

    def test_exact_preparation_passes_without_allocating_identifiers(self) -> None:
        result = self.verifier.verify_preparation()
        self.assertEqual(result["status"], "PASS_NO_REGISTRY_WRITE")
        self.assertEqual(result["unregistered_artwork_count"], 14)
        self.assertEqual(result["sku_count"], 84)
        self.assertEqual(result["identifiers_allocated"], 0)
        self.assertIs(result["registry_changed"], False)

    def test_profile_stage_requires_only_four_more_registry_chains(self) -> None:
        scopes = self.request["stage_scopes"]
        self.assertEqual(scopes["source_prep_1_registered"], ["1042"])
        self.assertEqual(
            scopes["profile_prep_5_registration_required"],
            ["1048", "1047", "1050", "1043"],
        )

    def test_all_84_exact_seller_articles_remain_in_the_accepted_matrix(self) -> None:
        matrix = json.loads(
            (ROOT / "pipeline" / "selected_15_format_size_wb_matrix_v1.0.json").read_text(encoding="utf-8")
        )
        required = set(self.request["stage_scopes"]["matrix_prep_15_registration_required"])
        rows = [item for item in matrix["artworks"] if str(item["artwork_id"]) in required]
        articles = [size["seller_article"] for item in rows for size in item["size_records"]]
        self.assertEqual(len(articles), 84)
        self.assertEqual(len(set(articles)), 84)

    def test_common_rules_are_separated_from_ki1042_only_facts(self) -> None:
        common = self.request["already_authoritative_common_facts"]
        pending = self.request["not_transferable_from_ki1042_without_direct_decision"]
        self.assertIs(common["gallery_wrap_required_for_all_holstory_paintings"], True)
        self.assertIs(common["moisture_resistant_surface_for_all_holstory_paintings"], True)
        self.assertEqual(common["product_depth_cm"], 1)
        self.assertEqual(pending["canvas_material"], "полиэстер")
        self.assertEqual(
            pending["package_contents"],
            "Картина на подрамнике; комплект для крепления; защитная упаковка",
        )

    def test_identifier_or_scope_mutations_fail_closed(self) -> None:
        hostile: list[dict[str, object]] = []
        allocated = copy.deepcopy(self.request)
        allocated["records"][0]["identifiers_allocated"] = 1
        hostile.append(allocated)
        invented = copy.deepcopy(self.request)
        invented["identity_rules"]["corporate_identifiers_or_variant_codes_may_be_invented"] = True
        hostile.append(invented)
        writing = copy.deepcopy(self.request)
        writing["scope"]["approved_registry_changed"] = True
        hostile.append(writing)
        reordered = copy.deepcopy(self.request)
        reordered["stage_scopes"]["matrix_prep_15_registration_required"][0:2] = list(
            reversed(reordered["stage_scopes"]["matrix_prep_15_registration_required"][0:2])
        )
        hostile.append(reordered)
        for payload in hostile:
            with self.subTest(payload=hostile.index(payload)):
                with self.assertRaises(self.verifier.PreparationError):
                    self.verifier.verify_preparation(self._write_request(payload))


if __name__ == "__main__":
    unittest.main()
