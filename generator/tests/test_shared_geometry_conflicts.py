from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
PROJECT_PATH = RUNTIME / "project.base.json"
sys.path.insert(0, str(RUNTIME))

import slide_geometry_policy as policy  # noqa: E402


EXPECTED_TEMPLATE_HASHES = {
    "07": "80f2c356a9b89e7c1ac5068ec15164a004eb30c9ac9304cca0ef68d2eb66f1a7",
    "08": "4273773687b81d8308f83a8bc5d09060189aaaf37fdb1607ef7d1153d55b2546",
}
EXPECTED_CONFLICT_DIGESTS = {
    "07": "c4dab74b957df36d98140a9df756ab7883170f283ada791bc372f86749848007",
    "08": "3742604b1cabac9c24460a0763dbf81abea86d2efa392e0250b4cd9e13b8036f",
}


def load_project() -> dict[str, object]:
    value = json.loads(PROJECT_PATH.read_text(encoding="utf-8-sig"))
    if type(value) is not dict:
        raise AssertionError("project base must be an object")
    return value


def reviewed_effective(slide_id: str) -> dict[str, object]:
    if slide_id == "07":
        return {
            "id": "07",
            "name": "Materials",
            "template": "07_Materials.png",
            "renderer": "verified_fact_guard",
            "verification_field": "materials_verified",
            "placeholder_title": "Материалы уточняются",
            "qa_text_regions": [[80, 360, 820, 850]],
            "adaptive_glass_rects": [[60, 300, 1026, 1308]],
            "qa_tone_exempt": True,
            "enabled": True,
            "_format_key": "vertical",
            policy.RESOLVED_TEMPLATE_SHA256_KEY: EXPECTED_TEMPLATE_HASHES["07"],
        }
    project = load_project()
    slides = project.get("slides")
    if type(slides) is not list:
        raise AssertionError("project slides must be a list")
    slide = next(
        item
        for item in slides
        if type(item) is dict and item.get("id") == slide_id
    )
    effective = policy.effective_slide_for_format(slide, "vertical")
    effective[policy.RESOLVED_TEMPLATE_SHA256_KEY] = EXPECTED_TEMPLATE_HASHES[
        slide_id
    ]
    return effective


class SharedGeometryConflictTests(unittest.TestCase):
    def test_negative_findings_are_exact_and_vertical_only(self) -> None:
        self.assertEqual(policy.POLICY_VERSION, "1.1")
        self.assertEqual(
            dict(policy.PINNED_GEOMETRY_BEARING_CONFLICTS),
            {
                (slide_id, "vertical"): digest
                for slide_id, digest in EXPECTED_CONFLICT_DIGESTS.items()
            },
        )
        self.assertEqual(
            dict(policy.PINNED_GEOMETRY_BEARING_ASSET_SHA256),
            {
                (slide_id, "vertical"): digest
                for slide_id, digest in EXPECTED_TEMPLATE_HASHES.items()
            },
        )
        with self.assertRaises(TypeError):
            policy.PINNED_GEOMETRY_BEARING_CONFLICTS[("07", "vertical")] = (
                "0" * 64
            )
        with self.assertRaises(TypeError):
            policy.PINNED_GEOMETRY_BEARING_ASSET_SHA256[("07", "vertical")] = (
                "0" * 64
            )

    def test_exact_reviewed_bytes_are_geometry_bearing_shared_conflicts(self) -> None:
        for slide_id in ("07", "08"):
            with self.subTest(slide_id=slide_id):
                effective = reviewed_effective(slide_id)
                self.assertEqual(
                    policy.canonical_effective_slide_digest(effective),
                    EXPECTED_CONFLICT_DIGESTS[slide_id],
                )
                capability = policy.classify_slide_geometry_capability(effective)
                self.assertEqual(capability.derived_class, policy.EXACT_SKU_GEOMETRY)
                self.assertEqual(
                    capability.trigger_codes,
                    (policy.TRIGGER_REVIEWED_ASSET_PRODUCT_GEOMETRY,),
                )
                self.assertIsNone(capability.neutral_certification_digest)
                audit = policy.audit_effective_slide(effective)
                self.assertEqual(audit.status, "BLOCKED")
                self.assertEqual(
                    audit.blocker_code,
                    policy.ERROR_SHARED_ASSET_CONFLICT,
                )
                self.assertEqual(audit.accepted_class, policy.GEOMETRY_NEUTRAL)
                self.assertEqual(audit.derived_class, policy.EXACT_SKU_GEOMETRY)

    def test_changed_asset_or_config_does_not_inherit_the_finding(self) -> None:
        for slide_id in ("08",):
            base = reviewed_effective(slide_id)
            changed_hash = dict(base)
            changed_hash[policy.RESOLVED_TEMPLATE_SHA256_KEY] = "0" * 64
            changed_config = copy.deepcopy(base)
            changed_config["_phase15_synthetic_change"] = True
            for candidate in (changed_hash, changed_config):
                with self.subTest(slide_id=slide_id):
                    capability = policy.classify_slide_geometry_capability(candidate)
                    self.assertEqual(
                        capability.derived_class,
                        policy.GEOMETRY_CLASS_UNPROVEN,
                    )
                    self.assertEqual(capability.trigger_codes, ())
                    audit = policy.audit_effective_slide(candidate)
                    self.assertEqual(audit.status, "BLOCKED")
                    self.assertEqual(audit.blocker_code, policy.ERROR_CLASS_UNPROVEN)

    def test_caller_label_cannot_create_or_preserve_a_negative_finding(self) -> None:
        base = reviewed_effective("08")
        candidate = dict(base)
        candidate["reviewed_geometry_conflict"] = True
        capability = policy.classify_slide_geometry_capability(candidate)
        self.assertEqual(capability.derived_class, policy.GEOMETRY_CLASS_UNPROVEN)
        self.assertNotIn(
            policy.TRIGGER_REVIEWED_ASSET_PRODUCT_GEOMETRY,
            capability.trigger_codes,
        )

    def test_nonvertical_forms_are_not_implicitly_classified(self) -> None:
        project = load_project()
        slides = project.get("slides")
        if type(slides) is not list:
            raise AssertionError("project slides must be a list")
        by_id = {
            item["id"]: item
            for item in slides
            if type(item) is dict and type(item.get("id")) is str
        }
        for slide_id in ("08",):
            for format_key in ("square", "horizontal"):
                with self.subTest(slide_id=slide_id, format_key=format_key):
                    with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
                        policy.effective_slide_for_format(by_id[slide_id], format_key)
                    self.assertEqual(
                        caught.exception.code,
                        policy.ERROR_FORMAT_VARIANT_MISSING,
                    )

    def test_error_messages_are_fixed_codes_only(self) -> None:
        sentinel = "PHASE15-SYNTHETIC-SENTINEL"
        candidate = reviewed_effective("08")
        candidate[sentinel] = sentinel
        audit = policy.audit_effective_slide(candidate)
        rendered = json.dumps(audit.__dict__ if hasattr(audit, "__dict__") else {
            "blocker_code": audit.blocker_code,
            "status": audit.status,
        })
        self.assertNotIn(sentinel, rendered)
        self.assertEqual(audit.blocker_code, policy.ERROR_CLASS_UNPROVEN)


if __name__ == "__main__":
    unittest.main()
