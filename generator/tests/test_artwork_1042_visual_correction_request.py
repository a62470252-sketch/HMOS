from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import sys
import unittest


GENERATOR = Path(__file__).resolve().parents[1]
ROOT = GENERATOR.parent
RUNTIME = GENERATOR / "runtime"
PROJECT_PATH = RUNTIME / "project.base.json"
REQUEST_PATH = ROOT / "pipeline" / "artwork_1042_visual_correction_request_v1.json"
APPLICATION_PATH = ROOT / "pipeline" / "artwork_1042_visual_corrections_applied_v1.json"
ACTIVATION_PATH = ROOT / "pipeline" / "artwork_1042_size_slide_activation_v1.json"
COPY_APPLICATION_PATH = ROOT / "pipeline" / "artwork_1042_marketplace_copy_application_v1.json"
MOBILE_HERO_APPLICATION_PATH = (
    ROOT / "pipeline" / "artwork_1042_mobile_hero_correction_application_v1.json"
)
sys.path.insert(0, str(RUNTIME))

import slide_geometry_policy  # noqa: E402


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _effective(slide: dict, template_sha256: str) -> dict:
    value = deepcopy(slide)
    value["_format_key"] = "vertical"
    value["_resolved_template_sha256"] = template_sha256
    return value


class Artwork1042VisualCorrectionRequestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.project = json.loads(PROJECT_PATH.read_text(encoding="utf-8-sig"))
        cls.request = json.loads(REQUEST_PATH.read_text(encoding="utf-8-sig"))
        cls.application = json.loads(
            APPLICATION_PATH.read_text(encoding="utf-8-sig")
        )
        cls.activation = json.loads(
            ACTIVATION_PATH.read_text(encoding="utf-8-sig")
        )
        cls.copy_application = json.loads(
            COPY_APPLICATION_PATH.read_text(encoding="utf-8-sig")
        )
        cls.mobile_hero_application = json.loads(
            MOBILE_HERO_APPLICATION_PATH.read_text(encoding="utf-8-sig")
        )
        cls.slides = {item["id"]: item for item in cls.project["slides"]}
        cls.changes = {item["slide_id"]: item for item in cls.request["changes"]}

    def test_prior_applications_are_historical_and_mobile_correction_binds_current(self) -> None:
        self.assertNotEqual(
            _sha256(PROJECT_PATH),
            self.application["applied_project_base_sha256"],
        )
        self.assertNotEqual(
            _sha256(PROJECT_PATH),
            self.activation["active_bindings"]["project_base"]["sha256"],
        )
        self.assertNotEqual(
            _sha256(PROJECT_PATH),
            self.copy_application["active_components"]["project"]["sha256"],
        )
        self.assertEqual(
            _sha256(PROJECT_PATH),
            self.mobile_hero_application["active_components"]["project"]["sha256"],
        )
        self.assertEqual(
            self.application["status"],
            "USER_APPROVED_APPLIED_NO_RENDER",
        )
        self.assertEqual(
            set(self.changes),
            {"01", "03", "05", "06", "ALL_MOBILE_320"},
        )
        self.assertEqual(_sha256(REQUEST_PATH), self.application["request_sha256"])
        self.assertTrue(self.application["configuration_changes_applied"])
        self.assertTrue(
            all(
                self.application[key] is False
                for key in (
                    "new_preview_executed",
                    "render_executed",
                    "ocr_executed",
                    "wb_action_executed",
                    "release_executed",
                    "push_executed",
                )
            )
        )

    def test_slide_01_proposed_copy_has_the_exact_new_certificate(self) -> None:
        change = self.changes["01"]
        slide = deepcopy(self.slides["01"])
        subtitle = next(
            item for item in slide["text_overlays"] if item["field"] == "hero_subtitle"
        )
        self.assertEqual(subtitle["default_text"], change["proposed_value"])
        self.assertEqual(
            _sha256(RUNTIME / slide["template"]),
            change["template_sha256"],
        )
        self.assertEqual(
            slide_geometry_policy.canonical_effective_slide_digest(
                _effective(slide, change["template_sha256"])
            ),
            change["proposed_geometry_certificate_sha256"],
        )
        subtitle["default_text"] = change["current_value"]
        self.assertEqual(
            slide_geometry_policy.canonical_effective_slide_digest(
                _effective(slide, change["template_sha256"])
            ),
            change["current_geometry_certificate_sha256"],
        )

    def test_slide_03_candidate_template_has_the_exact_proposed_certificate(self) -> None:
        change = self.changes["03"]
        slide = deepcopy(self.slides["03"])
        self.assertEqual(slide["template"], change["proposed_template"])
        self.assertEqual(
            _sha256(RUNTIME / slide["template"]),
            change["proposed_template_sha256"],
        )
        self.assertEqual(
            slide_geometry_policy.canonical_effective_slide_digest(
                _effective(slide, change["proposed_template_sha256"])
            ),
            change["proposed_geometry_certificate_sha256"],
        )
        proposed = _effective(slide, change["proposed_template_sha256"])
        self.assertEqual(
            slide_geometry_policy.canonical_effective_slide_digest(proposed),
            change["proposed_geometry_certificate_sha256"],
        )
        triggers = slide_geometry_policy._collect_exact_triggers(
            proposed,
            proposed["renderer"],
        )
        self.assertEqual(triggers, ())
        self.assertIs(change["candidate_content_visual_qa_approved"], False)

    def test_slide_05_neutral_heading_has_the_exact_new_certificate(self) -> None:
        change = self.changes["05"]
        slide = deepcopy(self.slides["05"])
        self.assertEqual(slide["qa_expected_texts"], [change["proposed_value"]])
        self.assertEqual(
            _sha256(RUNTIME / slide["template"]),
            change["template_sha256"],
        )
        self.assertEqual(
            slide_geometry_policy.canonical_effective_slide_digest(
                _effective(slide, change["template_sha256"])
            ),
            change["proposed_geometry_certificate_sha256"],
        )
        slide["qa_expected_texts"] = [change["current_value"]]
        self.assertEqual(
            slide_geometry_policy.canonical_effective_slide_digest(
                _effective(slide, change["template_sha256"])
            ),
            change["current_geometry_certificate_sha256"],
        )

    def test_slide_06_followup_supersedes_only_the_old_slide_06_proposal(self) -> None:
        change = self.changes["06"]
        slide = deepcopy(self.slides["06"])
        mobile = deepcopy(self.project["mobile_reflow_profiles"]["06"])
        desktop = deepcopy(self.project["desktop_semantic_profiles"]["06"])
        self.assertEqual(slide["qa_expected_texts"], change["proposed_qa_expected_texts"])
        self.assertNotIn("preserve_rendered", mobile)
        self.assertNotIn("preserve_rendered", desktop)
        self.assertEqual(len(mobile["zones"][0]["blocks"]), 1)
        heading = mobile["zones"][0]["blocks"][0]
        self.assertEqual(heading["font_size"], 22)
        self.assertEqual(heading["min_font_size"], 18)
        self.assertNotEqual(heading["font_size"], change["heading_font_size"])
        status_block = mobile["zones"][1]["blocks"][0]

        rendered = json.dumps(
            {"slide": slide, "mobile": mobile, "desktop": desktop},
            ensure_ascii=False,
        )
        self.assertNotIn("Для любого пространства", rendered)
        self.assertEqual(slide["qa_expected_texts"], ["Шесть размеров"])
        self.assertNotIn("text", status_block)
        self.assertEqual(
            status_block["slide_field"],
            "approved_seller_article_status",
        )
        self.assertEqual(status_block["font_size"], change["status_font_size"])
        self.assertEqual(status_block["min_font_size"], change["status_min_font_size"])
        self.assertEqual(slide["template"], self.activation["active_bindings"]["template"]["path"].removeprefix("generator/runtime/"))
        self.assertEqual(
            self.activation["geometry_policy"]["derived_class"],
            "EXACT_SKU_GEOMETRY",
        )
        self.assertFalse(self.activation["scope"]["preview_executed"])

    def test_watermark_fix_is_only_a_later_preview_verification_request(self) -> None:
        change = self.changes["ALL_MOBILE_320"]
        self.assertIs(change["source_change_required"], False)
        self.assertIs(change["new_preview_required_for_visual_confirmation"], True)


if __name__ == "__main__":
    unittest.main()
