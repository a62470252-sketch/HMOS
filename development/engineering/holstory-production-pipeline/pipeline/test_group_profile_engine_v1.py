"""Executable standard-library tests for group_profile_engine_v1."""

from __future__ import annotations

from collections import Counter, defaultdict
from hashlib import sha256
import inspect
import json
from pathlib import Path
import random
import shutil
import tempfile
import unittest

import group_profile_engine_v1 as engine


BASE_DIR = Path(__file__).resolve().parent

EXPECTED_MAPPING = {
    "518": ("GP-CEREMONIAL-FIGURE-01", "VCC-CEREMONIAL-FIGURE-01"),
    "510": ("GP-CEREMONIAL-FIGURE-01", "VCC-CEREMONIAL-FIGURE-01"),
    "525": ("GP-CEREMONIAL-FIGURE-01", "VCC-CEREMONIAL-FIGURE-01"),
    "512": ("GP-CEREMONIAL-FIGURE-01", "VCC-CEREMONIAL-FIGURE-01"),
    "966": ("GP-CEREMONIAL-FIGURE-01", "VCC-CEREMONIAL-FIGURE-01"),
    "1101": ("GP-LIGHT-LARGE-FLORAL-01", "VCC-LIGHT-LARGE-FLORAL-01"),
    "2008": ("GP-LIGHT-LARGE-FLORAL-01", "VCC-LIGHT-LARGE-FLORAL-01"),
    "1136": ("GP-LIGHT-LARGE-FLORAL-01", "VCC-LIGHT-LARGE-FLORAL-01"),
    "396": ("GP-LIGHT-LARGE-FLORAL-01", "VCC-LIGHT-LARGE-FLORAL-01"),
    "598": ("GP-LIGHT-LARGE-FLORAL-01", "VCC-LIGHT-LARGE-FLORAL-01"),
    "1048": ("GP-URBAN-REFLECTIONS-01", "VCC-URBAN-REFLECTIONS-01"),
    "1042": ("GP-URBAN-REFLECTIONS-01", "VCC-URBAN-REFLECTIONS-01"),
    "1047": ("GP-URBAN-REFLECTIONS-01", "VCC-URBAN-REFLECTIONS-01"),
    "1050": ("GP-URBAN-REFLECTIONS-01", "VCC-URBAN-REFLECTIONS-01"),
    "1043": ("GP-URBAN-REFLECTIONS-01", "VCC-URBAN-REFLECTIONS-01"),
}


def _copy_bundle(target: Path) -> None:
    for name in (
        "group_profiles_confirmation_v1.0.json",
        "group_profiles_candidate_v1.0.json",
        "holstory_11_slide_contract_v1.0.json",
    ):
        shutil.copy2(BASE_DIR / name, target / name)


def _load_json(path: Path):
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _save_json(path: Path, payload) -> None:
    with path.open("w", encoding="utf-8", newline="\n") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2)
        handle.write("\n")


def _sha256(path: Path) -> str:
    return sha256(path.read_bytes()).hexdigest()


def _update_confirmed_hash(target: Path, filename: str) -> None:
    confirmation_path = target / "group_profiles_confirmation_v1.0.json"
    confirmation = _load_json(confirmation_path)
    for record in confirmation["confirmed_definition_artifacts"]:
        if record["path"] == filename:
            record["sha256"] = _sha256(target / filename)
            break
    _save_json(confirmation_path, confirmation)


class GroupProfileEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.bundle = engine.load_confirmed_profile_bundle(BASE_DIR)

    def test_01_exact_three_profile_fifteen_artwork_mapping(self):
        self.assertEqual(len(self.bundle.profiles_by_id), 3)
        self.assertEqual(len(self.bundle.assignments_by_artwork_id), 15)
        actual = {
            artwork_id: (assignment[0], assignment[1])
            for artwork_id, assignment in self.bundle.assignments_by_artwork_id.items()
        }
        self.assertEqual(actual, EXPECTED_MAPPING)

    def test_02_boundary_artworks_are_preserved(self):
        for artwork_id in ("966", "396", "1043"):
            self.assertIn(artwork_id, self.bundle.assignments_by_artwork_id)
            selection = engine.select_group_profile(self.bundle, artwork_id, f"TEST-SKU-{artwork_id}")
            self.assertEqual(selection["selection_status"], "CONFIRMED_PILOT_SELECTION")

    def test_03_unknown_artwork_is_blocked(self):
        for artwork_id in ("965", "9999", "../525", "525.jpeg"):
            with self.subTest(artwork_id=artwork_id):
                with self.assertRaises(engine.ProfileSelectionError):
                    engine.select_group_profile(self.bundle, artwork_id, f"TEST-SKU-{artwork_id}")

    def test_04_blank_sku_is_blocked(self):
        with self.assertRaises(engine.ProfileSelectionError):
            engine.select_group_profile(self.bundle, "525", "")

    def test_04b_delimiter_and_control_characters_are_blocked(self):
        with self.assertRaises(engine.ProfileSelectionError):
            engine.select_group_profile(self.bundle, "525|518", "SKU-000001")
        with self.assertRaises(engine.ProfileSelectionError):
            engine.select_group_profile(self.bundle, "525", "SKU\n000001")

    def test_04c_expected_vcc_assertion_is_enforced(self):
        selection = engine.select_group_profile(
            self.bundle,
            "525",
            "SKU-000001",
            expected_vcc_id="VCC-CEREMONIAL-FIGURE-01",
        )
        self.assertEqual(selection["visual_collection_cluster_id"], "VCC-CEREMONIAL-FIGURE-01")
        with self.assertRaises(engine.ProfileSelectionError):
            engine.select_group_profile(
                self.bundle,
                "525",
                "SKU-000001",
                expected_vcc_id="VCC-URBAN-REFLECTIONS-01",
            )

    def test_05_same_input_is_byte_deterministic(self):
        first = engine.select_group_profile(self.bundle, "525", "SKU-000001")
        second = engine.select_group_profile(self.bundle, "525", "SKU-000001")
        first_bytes = json.dumps(first, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        second_bytes = json.dumps(second, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        self.assertEqual(first_bytes, second_bytes)
        self.assertEqual(first["render_contract_sha256"], second["render_contract_sha256"])

    def test_06_call_order_does_not_change_selection(self):
        ids = list(EXPECTED_MAPPING)
        expected = {
            artwork_id: engine.select_group_profile(self.bundle, artwork_id, f"TEST-SKU-{artwork_id}")
            for artwork_id in ids
        }
        random.Random(42).shuffle(ids)
        actual = {
            artwork_id: engine.select_group_profile(self.bundle, artwork_id, f"TEST-SKU-{artwork_id}")
            for artwork_id in ids
        }
        self.assertEqual(actual, expected)

    def test_07_pairwise_distance_and_repetition_caps(self):
        selections_by_profile = defaultdict(list)
        for artwork_id in EXPECTED_MAPPING:
            selection = engine.select_group_profile(self.bundle, artwork_id, f"TEST-SKU-{artwork_id}")
            selections_by_profile[selection["profile_id"]].append(selection)

        for profile_id, selections in selections_by_profile.items():
            self.assertEqual(len(selections), 5, profile_id)
            for left_index, left in enumerate(selections):
                for right in selections[left_index + 1 :]:
                    self.assertGreaterEqual(
                        engine.recipe_axis_distance(left["recipe_axes"], right["recipe_axes"]),
                        3,
                        profile_id,
                    )
            hero_counts = Counter(item["selected_visual_route"]["hero_layout"] for item in selections)
            scene_counts = Counter(item["selected_visual_route"]["scene_family"] for item in selections)
            self.assertLessEqual(max(hero_counts.values()), 2, profile_id)
            self.assertLessEqual(max(scene_counts.values()), 2, profile_id)

    def test_08_profiles_are_visually_distinct_by_confirmed_tokens(self):
        token_signatures = set()
        for profile in self.bundle.profiles_by_id.values():
            signature = (
                tuple(profile["color_system"]["representative_values"]),
                profile["typography"]["display"],
                profile["typography"]["body"],
                profile["geometry"]["grid"],
            )
            token_signatures.add(signature)
        self.assertEqual(len(token_signatures), 3)

    def test_09_profile_definition_byte_tamper_is_blocked(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir)
            _copy_bundle(target)
            profile_path = target / "group_profiles_candidate_v1.0.json"
            profile_path.write_bytes(profile_path.read_bytes() + b"\n")
            with self.assertRaises(engine.ConfirmationError):
                engine.load_confirmed_profile_bundle(target)

    def test_10_slide_contract_byte_tamper_is_blocked(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir)
            _copy_bundle(target)
            contract_path = target / "holstory_11_slide_contract_v1.0.json"
            contract_path.write_bytes(contract_path.read_bytes() + b"\n")
            with self.assertRaises(engine.ConfirmationError):
                engine.load_confirmed_profile_bundle(target)

    def test_11_reconfirmed_bad_recipe_is_still_blocked(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir)
            _copy_bundle(target)
            profile_path = target / "group_profiles_candidate_v1.0.json"
            payload = _load_json(profile_path)
            payload["variation_contract"]["pilot_recipes"][1]["axes"] = list(
                payload["variation_contract"]["pilot_recipes"][0]["axes"]
            )
            _save_json(profile_path, payload)
            _update_confirmed_hash(target, profile_path.name)
            with self.assertRaises(engine.ConfirmationError):
                engine.load_confirmed_profile_bundle(target)

    def test_12_secret_bearing_artifact_is_blocked_even_if_rehashed(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            target = Path(temp_dir)
            _copy_bundle(target)
            profile_path = target / "group_profiles_candidate_v1.0.json"
            payload = _load_json(profile_path)
            payload["api_key"] = "forbidden-test-credential-value"
            _save_json(profile_path, payload)
            _update_confirmed_hash(target, profile_path.name)
            with self.assertRaises(engine.ConfirmationError):
                engine.load_confirmed_profile_bundle(target)

    def test_13_no_network_client_or_embedded_endpoint(self):
        source = inspect.getsource(engine)
        for forbidden in ("import requests", "urllib.request", "http://", "https://"):
            self.assertNotIn(forbidden, source)

    def test_14_whole_pilot_requires_exact_sku_key_set(self):
        complete = {artwork_id: f"TEST-SKU-{artwork_id}" for artwork_id in EXPECTED_MAPPING}
        selections = engine.select_confirmed_pilot(self.bundle, complete)
        self.assertEqual(len(selections), 15)
        incomplete = dict(complete)
        incomplete.pop("525")
        with self.assertRaises(engine.ProfileSelectionError):
            engine.select_confirmed_pilot(self.bundle, incomplete)
        extra = dict(complete)
        extra["9999"] = "TEST-SKU-9999"
        with self.assertRaises(engine.ProfileSelectionError):
            engine.select_confirmed_pilot(self.bundle, extra)

    def test_15_selection_does_not_imply_generation_or_release(self):
        selection = engine.select_group_profile(self.bundle, "525", "SKU-000001")
        lifecycle = selection["lifecycle"]
        self.assertTrue(lifecycle["implementation_allowed"])
        self.assertFalse(lifecycle["pilot_generation_allowed_before_tests_pass"])
        self.assertFalse(lifecycle["automatic_extension_allowed"])
        self.assertFalse(lifecycle["ready_for_upload_implied"])
        binding = selection["implementation_binding"]
        self.assertEqual(binding["status"], "INCOMPLETE")
        self.assertFalse(binding["generation_allowed"])
        self.assertEqual(len(binding["unresolved_symbolic_axes"]), 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
