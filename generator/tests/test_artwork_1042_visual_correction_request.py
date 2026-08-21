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
        cls.slides = {item["id"]: item for item in cls.project["slides"]}
        cls.changes = {item["slide_id"]: item for item in cls.request["changes"]}

    def test_request_binds_the_exact_unchanged_active_project(self) -> None:
        self.assertEqual(
            _sha256(PROJECT_PATH),
            self.request["active_project_base_sha256"],
        )
        self.assertEqual(
            self.request["status"],
            "USER_APPROVAL_REQUIRED_NO_ACTIVE_CHANGE",
        )
        self.assertEqual(
            set(self.changes),
            {"01", "03", "05", "06", "ALL_MOBILE_320"},
        )
        self.assertTrue(all(value is False for value in self.request["scope"].values()))

    def test_slide_01_proposed_copy_has_the_exact_new_certificate(self) -> None:
        change = self.changes["01"]
        slide = deepcopy(self.slides["01"])
        subtitle = next(
            item for item in slide["text_overlays"] if item["field"] == "hero_subtitle"
        )
        self.assertEqual(subtitle["default_text"], change["current_value"])
        self.assertEqual(
            _sha256(RUNTIME / slide["template"]),
            change["template_sha256"],
        )
        self.assertEqual(
            slide_geometry_policy.canonical_effective_slide_digest(
                _effective(slide, change["template_sha256"])
            ),
            change["current_geometry_certificate_sha256"],
        )
        subtitle["default_text"] = change["proposed_value"]
        self.assertEqual(
            slide_geometry_policy.canonical_effective_slide_digest(
                _effective(slide, change["template_sha256"])
            ),
            change["proposed_geometry_certificate_sha256"],
        )

    def test_slide_03_candidate_template_has_the_exact_proposed_certificate(self) -> None:
        change = self.changes["03"]
        slide = deepcopy(self.slides["03"])
        self.assertEqual(slide["template"], change["current_template"])
        self.assertEqual(
            _sha256(RUNTIME / slide["template"]),
            change["current_template_sha256"],
        )
        self.assertEqual(
            slide_geometry_policy.canonical_effective_slide_digest(
                _effective(slide, change["current_template_sha256"])
            ),
            change["current_geometry_certificate_sha256"],
        )
        slide["template"] = change["proposed_template"]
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
        self.assertEqual(slide["qa_expected_texts"], [change["current_value"]])
        self.assertEqual(
            _sha256(RUNTIME / slide["template"]),
            change["template_sha256"],
        )
        self.assertEqual(
            slide_geometry_policy.canonical_effective_slide_digest(
                _effective(slide, change["template_sha256"])
            ),
            change["current_geometry_certificate_sha256"],
        )
        slide["qa_expected_texts"] = [change["proposed_value"]]
        self.assertEqual(
            slide_geometry_policy.canonical_effective_slide_digest(
                _effective(slide, change["template_sha256"])
            ),
            change["proposed_geometry_certificate_sha256"],
        )

    def test_slide_06_proposal_removes_claim_and_enlarges_status_copy(self) -> None:
        change = self.changes["06"]
        slide = deepcopy(self.slides["06"])
        mobile = deepcopy(self.project["mobile_reflow_profiles"]["06"])
        desktop = deepcopy(self.project["desktop_semantic_profiles"]["06"])
        self.assertIn("Для любого пространства", slide["qa_expected_texts"])

        slide["qa_expected_texts"] = list(change["proposed_qa_expected_texts"])
        mobile.pop("preserve_rendered", None)
        desktop.pop("preserve_rendered", None)
        mobile["zones"][0]["blocks"] = [
            {
                "expected_index": 0,
                "role": "heading",
                "priority": "critical",
                "font_size": change["heading_font_size"],
                "min_font_size": change["heading_min_font_size"],
                "divider_after": True,
            }
        ]
        status_block = mobile["zones"][1]["blocks"][0]
        status_block["text"] = change["status_text"]
        status_block["font_size"] = change["status_font_size"]
        status_block["min_font_size"] = change["status_min_font_size"]

        rendered = json.dumps(
            {"slide": slide, "mobile": mobile, "desktop": desktop},
            ensure_ascii=False,
        )
        self.assertNotIn("Для любого пространства", rendered)
        self.assertEqual(slide["qa_expected_texts"], ["Шесть размеров"])
        self.assertNotIn("preserve_rendered", mobile)
        self.assertNotIn("preserve_rendered", desktop)
        self.assertGreaterEqual(status_block["font_size"], 14)
        self.assertGreaterEqual(status_block["min_font_size"], 12)
        self.assertEqual(change["geometry_class_remains"], "EXACT_SKU_GEOMETRY")
        self.assertIs(change["geometry_certificate_replacement_required"], False)

    def test_watermark_fix_is_only_a_later_preview_verification_request(self) -> None:
        change = self.changes["ALL_MOBILE_320"]
        self.assertIs(change["source_change_required"], False)
        self.assertIs(change["new_preview_required_for_visual_confirmation"], True)


if __name__ == "__main__":
    unittest.main()
