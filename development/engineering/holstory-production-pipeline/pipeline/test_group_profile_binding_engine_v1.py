"""Standard-library tests for implementation-only Group Profile bindings."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

import group_profile_binding_engine_v1 as bindings
import group_profile_engine_v1 as profiles


BASE_DIR = Path(__file__).resolve().parent
MANIFEST = BASE_DIR / "group_profile_implementation_bindings_candidate_v1.0.json"


class BindingEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = profiles.load_confirmed_profile_bundle(BASE_DIR)
        cls.loaded = bindings.load_binding_manifest(MANIFEST, cls.bundle)

    def test_01_three_confirmed_profiles_are_bound_exactly(self):
        self.assertEqual(set(self.loaded["profile_bindings_by_id"]), set(self.bundle.profiles_by_id))

    def test_02_all_symbolic_axes_resolve_for_all_fifteen_artworks(self):
        for artwork_id in self.bundle.assignments_by_artwork_id:
            selection = profiles.select_group_profile(self.bundle, artwork_id, f"TEST-SKU-{artwork_id}")
            resolved = bindings.resolve_candidate_binding(selection, self.loaded)
            self.assertEqual(resolved["profile_id"], selection["profile_id"])
            self.assertEqual(set(resolved["resolved_logic"]), {
                "hero_layout",
                "angle_route",
                "scene_family",
                "background_route",
                "detail_route",
                "copy_shape",
            })

    def test_03_binding_resolution_is_deterministic(self):
        selection = profiles.select_group_profile(self.bundle, "525", "SKU-000001")
        first = bindings.resolve_candidate_binding(selection, self.loaded)
        second = bindings.resolve_candidate_binding(selection, self.loaded)
        self.assertEqual(first, second)
        self.assertEqual(first["binding_resolution_sha256"], second["binding_resolution_sha256"])

    def test_04_candidate_bindings_cannot_generate(self):
        selection = profiles.select_group_profile(self.bundle, "525", "SKU-000001")
        resolved = bindings.resolve_candidate_binding(selection, self.loaded)
        self.assertEqual(resolved["binding_status"], "LOGIC_COMPLETE_ASSETS_PENDING")
        self.assertIsNone(resolved["asset_pack"])
        self.assertFalse(resolved["generation_allowed"])
        self.assertGreaterEqual(len(resolved["unresolved_requirements"]), 1)

    def test_05_profile_hash_mismatch_is_blocked(self):
        payload = json.loads(MANIFEST.read_text(encoding="utf-8"))
        payload["immutable_sources"]["profile_definition_sha256"] = "0" * 64
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "bindings.json"
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(bindings.BindingError):
                bindings.load_binding_manifest(path, self.bundle)

    def test_06_remote_path_or_endpoint_is_blocked(self):
        payload = json.loads(MANIFEST.read_text(encoding="utf-8"))
        payload["runtime_contract"]["asset_path_policy"] = "https://example.invalid/assets"
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "bindings.json"
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(bindings.BindingError):
                bindings.load_binding_manifest(path, self.bundle)

    def test_07_protected_generator_field_cannot_be_unprotected(self):
        payload = json.loads(MANIFEST.read_text(encoding="utf-8"))
        payload["project_override_policy"]["forbidden"].remove("slide.renderer")
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "bindings.json"
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(bindings.BindingError):
                bindings.load_binding_manifest(path, self.bundle)

    def test_08_changed_confirmed_hero_meaning_is_blocked(self):
        payload = json.loads(MANIFEST.read_text(encoding="utf-8"))
        payload["profile_bindings"][0]["hero"]["H1"] = "invented_layout"
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "bindings.json"
            path.write_text(json.dumps(payload, ensure_ascii=False), encoding="utf-8")
            with self.assertRaises(bindings.BindingError):
                bindings.load_binding_manifest(path, self.bundle)


if __name__ == "__main__":
    unittest.main(verbosity=2)
