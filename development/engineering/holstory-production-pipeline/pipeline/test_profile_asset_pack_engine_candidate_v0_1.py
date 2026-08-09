"""
Engineering candidate tests; not approved Project Knowledge.

Candidate tests for the local-only HOLSTORY asset-pack validator.
These tests are not an authorization to render or release.
"""

from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import profile_asset_pack_engine_candidate_v0_1 as engine


SLOTS = [
    "BG-HERO-01",
    "BG-ATMOSPHERE-01",
    "SCENE-INTERIOR-01",
    "SYSTEM-PALETTE-01",
    "SYSTEM-DETAIL-01",
    "SYSTEM-SIZE-01",
    "SYSTEM-MATERIAL-01",
    "SYSTEM-COMPLETE-01",
    "SCENE-GIFT-01",
    "BG-CLOSING-01",
    "SYSTEM-SUPPORT-01",
    "TEXTURE-PRIMARY-01",
    "LIGHT-PRIMARY-01",
    "SHADOW-PRODUCT-01",
    "ACCENT-SYSTEM-01",
    "TYPE-DISPLAY-01",
    "TYPE-UTILITY-01",
]


def write_json(path: Path, value: dict) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def blueprint() -> dict:
    return {
        "artifact_type": "HOLSTORY_PROFILE_ASSET_PACK_BLUEPRINTS",
        "shared_pack_contract": {
            "required_slots": [{"slot_id": slot_id} for slot_id in SLOTS]
        },
        "profiles": [
            {
                "profile_id": profile_id,
                "pack_id": engine.EXPECTED_PACKS[profile_id],
                "artwork_ids": artwork_ids,
            }
            for profile_id, artwork_ids in engine.EXPECTED_ARTWORKS.items()
        ],
    }


def manifest(profile_id: str, ready: bool = False) -> dict:
    slots = []
    for slot_id in SLOTS:
        slots.append(
            {
                "slot_id": slot_id,
                "local_path": None,
                "sha256": None,
                "provenance_record": None,
                "license_record": None,
                "status": "MISSING",
            }
        )
    value = {
        "artifact_type": "HOLSTORY_PROFILE_ASSET_PACK_MANIFEST",
        "project_knowledge_status": "ENGINEERING_CANDIDATE_REVIEW_REQUIRED",
        "governance": {
            "approved_project_knowledge": False,
            "production_eligible": False,
            "release_eligible": False,
        },
        "artifact_status": (
            engine.READY_ARTIFACT_STATUS if ready else "INCOMPLETE_ASSETS_MISSING"
        ),
        "pack_id": engine.EXPECTED_PACKS[profile_id],
        "profile_id": profile_id,
        "artwork_ids": engine.EXPECTED_ARTWORKS[profile_id],
        "asset_root": f"packs/{engine.EXPECTED_PACKS[profile_id]}",
        "pack_sha256": None,
        "required_slot_count": 17,
        "slots": slots,
        "runtime_policy": {
            "local_only": True,
            "no_remote_urls": True,
            "no_embedded_secrets": True,
            "missing_slot_behavior": "BLOCK_GENERATION",
            "wrong_profile_behavior": "BLOCK_GENERATION",
            "generic_fallback_allowed": False,
            "product_wrap_content_source_policy": "EXACT_SKU_SOURCE_ONLY",
            "profile_asset_may_replace_product_wrap_content": False,
            "image_generation_performed": False,
        },
        "readiness": {
            "present_slot_count": 17 if ready else 0,
            "missing_slot_count": 0 if ready else 17,
            "human_visual_direction_approved": True,
            "human_asset_pack_qa_approved": ready,
            "generation_allowed": ready,
        },
    }
    return value


def make_ready_files(root: Path, value: dict) -> None:
    pack_root = root / value["asset_root"]
    pack_root.mkdir(parents=True)
    for index, slot in enumerate(value["slots"]):
        filename = f"{index + 1:02d}-{slot['slot_id'].lower()}.bin"
        target = pack_root / filename
        target.write_bytes(f"fixture:{slot['slot_id']}".encode("ascii"))
        slot.update(
            {
                "local_path": filename,
                "sha256": sha256(target),
                "provenance_record": "LOCAL_TEST_FIXTURE",
                "license_record": "TEST_ONLY_NOT_FOR_RELEASE",
                "status": "READY",
            }
        )
    value["pack_sha256"] = engine.compute_pack_sha256(value)


class AssetPackEngineCandidateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.blueprint_path = self.root / "blueprints.json"
        write_json(self.blueprint_path, blueprint())

    def tearDown(self) -> None:
        self.temp.cleanup()

    def write_manifest(self, profile_id: str, value: dict) -> Path:
        path = self.root / f"{profile_id}.json"
        write_json(path, value)
        return path

    def test_exact_profiles_and_required_966(self) -> None:
        self.assertEqual(len(engine.EXPECTED_ARTWORKS), 3)
        self.assertEqual(sum(map(len, engine.EXPECTED_ARTWORKS.values())), 15)
        all_ids = sum(engine.EXPECTED_ARTWORKS.values(), [])
        self.assertIn(966, all_ids)
        self.assertNotIn(965, all_ids)

    def test_incomplete_pack_is_blocked_without_fallback(self) -> None:
        profile = "GP-CEREMONIAL-FIGURE-01"
        path = self.write_manifest(profile, manifest(profile))
        report = engine.inspect_pack(path, self.blueprint_path, self.root)
        self.assertEqual(report["gate_status"], "BLOCKED_MISSING_ASSETS")
        self.assertEqual(report["missing_slot_count"], 17)
        self.assertFalse(report["generation_allowed"])
        self.assertFalse(report["fallback_used"])

    def test_ready_hash_pinned_pack_passes(self) -> None:
        profile = "GP-CEREMONIAL-FIGURE-01"
        value = manifest(profile, ready=True)
        make_ready_files(self.root, value)
        path = self.write_manifest(profile, value)
        report = engine.inspect_pack(path, self.blueprint_path, self.root)
        self.assertEqual(report["gate_status"], "READY")
        self.assertEqual(report["present_slot_count"], 17)
        self.assertTrue(report["generation_allowed"])

    def test_wrong_profile_membership_is_rejected(self) -> None:
        profile = "GP-CEREMONIAL-FIGURE-01"
        value = manifest(profile)
        value["artwork_ids"] = [518, 510, 525, 512, 965]
        path = self.write_manifest(profile, value)
        with self.assertRaises(engine.AssetPackError):
            engine.inspect_pack(path, self.blueprint_path, self.root)

    def test_parent_path_traversal_is_blocked(self) -> None:
        profile = "GP-CEREMONIAL-FIGURE-01"
        value = manifest(profile, ready=True)
        make_ready_files(self.root, value)
        value["slots"][0]["local_path"] = "../escape.bin"
        value["pack_sha256"] = engine.compute_pack_sha256(value)
        path = self.write_manifest(profile, value)
        report = engine.inspect_pack(path, self.blueprint_path, self.root)
        self.assertEqual(report["gate_status"], "BLOCKED_INVALID_ASSET_PACK")
        self.assertTrue(any("traversal" in item for item in report["errors"]))

    def test_remote_url_is_blocked(self) -> None:
        profile = "GP-CEREMONIAL-FIGURE-01"
        value = manifest(profile, ready=True)
        make_ready_files(self.root, value)
        value["slots"][0]["local_path"] = "https://example.invalid/asset.png"
        value["pack_sha256"] = engine.compute_pack_sha256(value)
        path = self.write_manifest(profile, value)
        report = engine.inspect_pack(path, self.blueprint_path, self.root)
        self.assertTrue(any("remote URL" in item for item in report["errors"]))

    def test_asset_hash_mismatch_is_blocked(self) -> None:
        profile = "GP-CEREMONIAL-FIGURE-01"
        value = manifest(profile, ready=True)
        make_ready_files(self.root, value)
        value["slots"][0]["sha256"] = "0" * 64
        value["pack_sha256"] = engine.compute_pack_sha256(value)
        path = self.write_manifest(profile, value)
        report = engine.inspect_pack(path, self.blueprint_path, self.root)
        self.assertTrue(any("SHA-256 mismatch" in item for item in report["errors"]))

    def test_human_qa_is_required(self) -> None:
        profile = "GP-CEREMONIAL-FIGURE-01"
        value = manifest(profile, ready=True)
        make_ready_files(self.root, value)
        value["readiness"]["human_asset_pack_qa_approved"] = False
        value["pack_sha256"] = engine.compute_pack_sha256(value)
        path = self.write_manifest(profile, value)
        report = engine.inspect_pack(path, self.blueprint_path, self.root)
        self.assertTrue(any("Human asset-pack QA" in item for item in report["errors"]))

    def test_secret_bearing_manifest_is_rejected(self) -> None:
        profile = "GP-CEREMONIAL-FIGURE-01"
        value = manifest(profile)
        value["api_key"] = "forbidden-test-credential"
        path = self.write_manifest(profile, value)
        with self.assertRaises(engine.AssetPackError):
            engine.inspect_pack(path, self.blueprint_path, self.root)

    def test_registry_requires_all_three_profiles(self) -> None:
        paths = []
        for profile in engine.EXPECTED_ARTWORKS:
            value = manifest(profile)
            paths.append(self.write_manifest(profile, value))
        report = engine.inspect_pack_registry(paths, self.blueprint_path, self.root)
        self.assertEqual(report["pack_count"], 3)
        self.assertEqual(report["blocked_pack_count"], 3)
        self.assertFalse(report["generation_allowed"])

    def test_route_blocks_965_unknown_and_unready_pack(self) -> None:
        paths = []
        for profile in engine.EXPECTED_ARTWORKS:
            value = manifest(profile)
            paths.append(self.write_manifest(profile, value))
        registry = engine.inspect_pack_registry(paths, self.blueprint_path, self.root)
        with self.assertRaises(engine.AssetPackError):
            engine.route_pack_for_artwork(965, registry)
        with self.assertRaises(engine.AssetPackError):
            engine.route_pack_for_artwork(999999, registry)
        with self.assertRaises(engine.AssetPackError):
            engine.route_pack_for_artwork(525, registry)

    def test_profile_pack_cannot_replace_gallery_wrap_content(self) -> None:
        profile = "GP-CEREMONIAL-FIGURE-01"
        value = manifest(profile)
        value["runtime_policy"][
            "profile_asset_may_replace_product_wrap_content"
        ] = True
        path = self.write_manifest(profile, value)
        with self.assertRaises(engine.AssetPackError):
            engine.inspect_pack(path, self.blueprint_path, self.root)

    def test_memory_gate_is_exactly_one_gb(self) -> None:
        with self.assertRaises(engine.AssetPackError):
            engine.assert_memory_for_heavy_work(1023.99)
        engine.assert_memory_for_heavy_work(1024)


if __name__ == "__main__":
    unittest.main()
