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
    "01": "80eb579345cc5b930d874601e6977fd9aa669e1276d2ec7c6d4257c826e3e982",
    "02": "33075efb0becf6cf2a69967eacce376dac620dbd0e0fd37d163ff3b2cb0307bd",
    "03": "908b783f5cabd36aeb67c998fe191c5d8b6f6ddc629fcf90eb52a00a5c465c06",
    "04": "142a15a436272622952cf9fd6c3228044538caad43dabb1ac75144c8fa7f0186",
    "07": "80f2c356a9b89e7c1ac5068ec15164a004eb30c9ac9304cca0ef68d2eb66f1a7",
    "08": "4273773687b81d8308f83a8bc5d09060189aaaf37fdb1607ef7d1153d55b2546",
    "09": "736cab792967bb15ae6cbabeea99b8c02f83f0d78b99ae306a6917b53bd4f935",
    "10": "d97eb91c61dda1a4086daa2be8e6e8325b1b6f14f1577746262b03d49ebd824e",
}
EXPECTED_CONFLICT_DIGESTS = {
    "01": "2ce0f849dcecc8f975162032abd8d327dbc0ad7eb7f1ca894b3b6f666361faea",
    "02": "da9088a36a3c1e4a75750181cc8e88b25df5b54284ba8b19bb899a3d6f3baaae",
    "03": "045e5eb5021c3d058e790100f42dffd2acc32499dc9d51208681b02c1a4cbc07",
    "04": "0b73239ad80952e9721b5d6bf652f973d7bd19bc87b2707a52f7287f7f34bbdc",
    "07": "c4dab74b957df36d98140a9df756ab7883170f283ada791bc372f86749848007",
    "08": "3742604b1cabac9c24460a0763dbf81abea86d2efa392e0250b4cd9e13b8036f",
    "09": "4e74a2a31a9c6c589c0dc2de87a073e1d942c59f37524b9c8e981e49849a132f",
    "10": "957ade0909720e22ddab9b8b9ee16cae6d5e600fc92f53ec1ba6968fbc7441e9",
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
    if slide_id == "08":
        return {
            "id": "08",
            "name": "Completeness",
            "template": "08_Completeness.png",
            "renderer": "verified_fact_guard",
            "verification_field": "package_contents_verified",
            "placeholder_title": "Комплектация уточняется",
            "qa_text_regions": [[80, 360, 820, 850]],
            "adaptive_glass_rects": [[60, 300, 1026, 1308]],
            "qa_tone_exempt": True,
            "enabled": True,
            "_format_key": "vertical",
            policy.RESOLVED_TEMPLATE_SHA256_KEY: EXPECTED_TEMPLATE_HASHES["08"],
        }
    if slide_id == "09":
        return {
            "id": "09",
            "name": "Gift",
            "template": "layered_templates/09_Gift_SEMANTIC_CLEAN.png",
            "template_scope": "local",
            "lighting_template": "09_Gift.png",
            "renderer": "artwork_quads",
            "palette_strength": 0.22,
            "qa_expected_texts": ["Подарок, наполненный красотой"],
            "qa_text_regions": [[25, 45, 350, 1080]],
            "adaptive_glass_rects": [
                [60, 356, 308, 566],
                [60, 583, 308, 798],
                [60, 810, 308, 1025],
                [60, 1040, 308, 1248],
            ],
            "regression_regions": [
                {"name": "left_hand", "rect": [300, 500, 355, 610]},
                {"name": "right_hand", "rect": [715, 495, 790, 650]},
                {"name": "canvas_bottom", "rect": [315, 800, 760, 885]},
            ],
            "enabled": True,
            "placements": [
                {
                    "quad": [[397, 303], [894, 284], [894, 1039], [397, 1023]],
                    "right_side_quad": [[894, 284], [907, 278], [907, 1033], [894, 1039]],
                    "top_side_quad": [[390, 300], [907, 278], [894, 284], [397, 303]],
                    "occlusion_restore_rects": [[370, 610, 420, 725], [870, 600, 930, 760]],
                    "foreground_depth": {
                        "enabled": True,
                        "include_skin_seed": True,
                        "skin_only": True,
                        "dilate": False,
                        "skin_saturation_min": 70,
                        "maximum_area_ratio": 0.025,
                        "maximum_component_aspect": 7,
                        "feather_sigma": 0.58,
                    },
                    "auto_side_shading": False,
                    "side_shading_outer": 0.66,
                    "side_shading_seam": 0.78,
                    "top_side_shading_outer": 0.76,
                    "top_side_shading_seam": 0.9,
                    "bottom_side_shading_seam": 0.67,
                    "bottom_side_shading_outer": 0.54,
                    "mount_mode": "held",
                    "scene_luminance_strength": 0.035,
                    "light_from": [1, -0.15],
                    "edge_highlight_opacity": 0.07,
                    "edge_shade_opacity": 0.08,
                    "brightness": 0.85,
                    "contrast": 0.93,
                    "saturation": 0.82,
                    "light_corners": [1.04, 0.91, 0.94, 0.99],
                    "warmth_corners": [0.01, 0.035, 0.1, 0.03],
                    "ambient_rgb": [211, 178, 148],
                    "ambient_strength": 0.09,
                    "right_edge_shadow": 0.13,
                    "shadow_offset": [13, 11],
                    "shadow_sigma": 16,
                    "shadow_opacity": 0,
                    "bevel_strength": 0.06,
                }
            ],
            "_format_key": "vertical",
            policy.RESOLVED_TEMPLATE_SHA256_KEY: EXPECTED_TEMPLATE_HASHES["09"],
            policy.RESOLVED_LIGHTING_TEMPLATE_SHA256_KEY: "36b444cce67dbcffdee80ce42255d36697d44c3656bec7f6a1b4938949915492",
        }
    if slide_id == "10":
        return {
            "id": "10",
            "name": "Closing",
            "template": "layered_templates/10_Closing_SEMANTIC_CLEAN.png",
            "template_scope": "local",
            "lighting_template": "10_Closing.png",
            "renderer": "artwork_quads",
            "palette_strength": 0.22,
            "qa_expected_texts": ["Дом, наполненный гармонией"],
            "qa_text_regions": [[20,90,400,540]],
            "regression_regions": [{"name": "canvas", "rect": [370,120,800,790]}],
            "enabled": True,
            "placements": [{
                "quad": [[458,183],[941,157],[941,938],[458,910]],
                "right_side_quad": [[941,157],[955,166],[955,929],[941,938]],
                "mount_mode": "embedded",
                "scene_luminance_strength": 0.03,
                "light_from": [-1,-0.3],
                "contact_shadow_opacity": 0.34,
                "cast_shadow_opacity": 0.19,
                "side_source_fraction": 0.03,
                "auto_side_shading": False,
                "side_shading_outer": 0.64,
                "side_shading_seam": 0.78,
                "side_edge_shadow": 0.18,
                "brightness": 0.91,
                "contrast": 0.95,
                "saturation": 0.87,
                "light_corners": [1.05,0.96,0.98,1.01],
                "warmth_corners": [0.004,0.015,0.035,0.012],
                "right_edge_shadow": 0.11,
                "shadow_offset": [13,10],
                "shadow_sigma": 15,
                "shadow_opacity": 0.07,
                "bevel_strength": 0.06,
            }],
            "_format_key": "vertical",
            policy.RESOLVED_TEMPLATE_SHA256_KEY: EXPECTED_TEMPLATE_HASHES["10"],
            policy.RESOLVED_LIGHTING_TEMPLATE_SHA256_KEY: "a40485c3b534e9e5f4476264dc3b1e4f95d2ce1242ed05e64d06ae0618b6c2ac",
        }
    raise AssertionError("unsupported historical slide")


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
        for slide_id in ("07", "08", "09", "10"):
            with self.subTest(slide_id=slide_id):
                effective = reviewed_effective(slide_id)
                self.assertEqual(
                    policy.canonical_effective_slide_digest(effective),
                    EXPECTED_CONFLICT_DIGESTS[slide_id],
                )
                if slide_id == "10":
                    with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
                        policy.classify_slide_geometry_capability(effective)
                    self.assertEqual(caught.exception.code, policy.ERROR_LEGACY_OVERRIDE)
                    continue
                capability = policy.classify_slide_geometry_capability(effective)
                self.assertEqual(capability.derived_class, policy.EXACT_SKU_GEOMETRY)
                if slide_id in {"07", "08"}:
                    self.assertEqual(
                        capability.trigger_codes,
                        (policy.TRIGGER_REVIEWED_ASSET_PRODUCT_GEOMETRY,),
                    )
                else:
                    self.assertEqual(
                        capability.trigger_codes,
                        (
                            policy.TRIGGER_DEPTH,
                            policy.TRIGGER_DESTINATION_QUAD,
                            policy.TRIGGER_PRODUCT_FORM_SHADOW,
                            policy.TRIGGER_PRODUCT_PROJECTION,
                            policy.TRIGGER_RENDERER,
                            policy.TRIGGER_REVIEWED_ASSET_PRODUCT_GEOMETRY,
                            policy.TRIGGER_SIDE_PLANE,
                        ),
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
        for slide_id in ("08", "09", "10"):
            base = reviewed_effective(slide_id)
            changed_hash = dict(base)
            changed_hash[policy.RESOLVED_TEMPLATE_SHA256_KEY] = "0" * 64
            changed_config = copy.deepcopy(base)
            changed_config["_phase15_synthetic_change"] = True
            for candidate in (changed_hash, changed_config):
                with self.subTest(slide_id=slide_id):
                    if slide_id in {"08", "10"}:
                        with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
                            policy.classify_slide_geometry_capability(candidate)
                        self.assertEqual(caught.exception.code, policy.ERROR_NEUTRAL_CERTIFICATE_INVALID if slide_id == "08" else policy.ERROR_LEGACY_OVERRIDE)
                    else:
                        capability = policy.classify_slide_geometry_capability(candidate)
                        self.assertEqual(capability.derived_class, policy.EXACT_SKU_GEOMETRY)
                        self.assertNotIn(
                            policy.TRIGGER_REVIEWED_ASSET_PRODUCT_GEOMETRY,
                            capability.trigger_codes,
                        )
                        audit = policy.audit_effective_slide(candidate)
                        self.assertEqual(audit.status, "BLOCKED")
                        self.assertEqual(
                            audit.blocker_code,
                            policy.ERROR_CLASS_CONTRACT_MISMATCH,
                        )

    def test_caller_label_cannot_create_or_preserve_a_negative_finding(self) -> None:
        base = reviewed_effective("08")
        candidate = dict(base)
        candidate["reviewed_geometry_conflict"] = True
        with self.assertRaises(policy.SlideGeometryPolicyError) as caught:
            policy.classify_slide_geometry_capability(candidate)
        self.assertEqual(caught.exception.code, policy.ERROR_NEUTRAL_CERTIFICATE_INVALID)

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
        for slide_id in ("08", "09", "10"):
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
        rendered = json.dumps({"blocker_code": audit.blocker_code, "status": audit.status})
        self.assertNotIn(sentinel, rendered)
        self.assertEqual(audit.blocker_code, policy.ERROR_NEUTRAL_CERTIFICATE_INVALID)


if __name__ == "__main__":
    unittest.main()
