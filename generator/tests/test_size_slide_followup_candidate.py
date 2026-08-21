from __future__ import annotations

import ast
import hashlib
import json
from pathlib import Path
import struct
import sys
import unittest
import zlib


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
SOURCE = RUNTIME / "size_slide_followup_candidate.py"
PROJECT_GENERATOR = RUNTIME / "project_generator.py"
PROJECT = RUNTIME / "project.base.json"
TEMPLATE = RUNTIME / "layered_templates" / "06_Sizes_TEXT_FREE_GEOMETRY_CLEAN_AI_R1.png"
RECORD = GENERATOR.parents[0] / "pipeline" / "artwork_1042_size_slide_candidate_v1.json"
sys.path.insert(0, str(RUNTIME))

import size_slide_followup_candidate as candidate  # noqa: E402


class SizeSlideFollowupCandidateTests(unittest.TestCase):
    def test_exact_plan_has_six_cards_no_identity_copy_and_no_overlap(self) -> None:
        plan = candidate.plan_size_slide_followup()
        self.assertIs(candidate.validate_size_slide_followup_plan(plan), plan)
        summary = candidate.safe_size_slide_followup_summary(plan)
        self.assertEqual(summary["status"], "CANDIDATE_NOT_ACTIVE")
        self.assertEqual(summary["card_count"], 6)
        self.assertEqual(summary["selected_size"], "28×35")
        self.assertEqual(summary["layout_overlap_count"], 0)
        self.assertFalse(summary["identity_labels_displayed"])
        self.assertFalse(summary["active_configuration_changed"])
        self.assertFalse(summary["preview_execution_allowed"])
        self.assertFalse(summary["render_execution_allowed"])
        self.assertFalse(summary["wb_action_allowed"])
        self.assertFalse(summary["release_execution_allowed"])
        self.assertFalse(summary["push_allowed"])

    def test_every_canonical_selected_size_has_one_selected_card(self) -> None:
        for size in candidate.CANONICAL_SIZES:
            with self.subTest(size=size):
                plan = candidate.plan_size_slide_followup(size)
                selected = [card.size for card in plan.cards if card.selected]
                self.assertEqual(selected, [size])

    def test_mobile_320_375_430_regions_do_not_overlap_or_touch_service_footer(self) -> None:
        for width in candidate.MOBILE_WIDTHS:
            with self.subTest(width=width):
                summary = candidate.mobile_layout_summary(width)
                self.assertEqual(summary["overlap_count"], 0)
                self.assertGreaterEqual(summary["bottom_service_margin_px"], 40)
                self.assertLessEqual(summary["title_rect"][3], summary["card_zone"][1])
                self.assertLessEqual(summary["card_zone"][3], summary["status_rect"][1])

    def test_hostile_or_mutated_candidate_fails_one_fixed_code(self) -> None:
        with self.assertRaises(candidate.SizeSlideCandidateError) as raised:
            candidate.plan_size_slide_followup("28x35")
        self.assertEqual(raised.exception.code, "SSC001_CANDIDATE_INVALID")
        plan = candidate.plan_size_slide_followup()
        object.__setattr__(plan, "seller_articles_displayed", True)
        with self.assertRaises(candidate.SizeSlideCandidateError) as raised:
            candidate.validate_size_slide_followup_plan(plan)
        self.assertEqual(raised.exception.code, "SSC001_CANDIDATE_INVALID")

    def test_candidate_png_is_exact_rgb_crc_valid_and_manifest_retained(self) -> None:
        payload = TEMPLATE.read_bytes()
        self.assertEqual(len(payload), 1_567_749)
        self.assertEqual(
            hashlib.sha256(payload).hexdigest(),
            candidate.EXPECTED_TEMPLATE_SHA256,
        )
        self.assertEqual(payload[:8], b"\x89PNG\r\n\x1a\n")
        offset = 8
        chunks: list[tuple[bytes, bytes]] = []
        while offset < len(payload):
            length = struct.unpack(">I", payload[offset : offset + 4])[0]
            chunk_type = payload[offset + 4 : offset + 8]
            data = payload[offset + 8 : offset + 8 + length]
            expected_crc = struct.unpack(">I", payload[offset + 8 + length : offset + 12 + length])[0]
            self.assertEqual(zlib.crc32(chunk_type + data) & 0xFFFFFFFF, expected_crc)
            chunks.append((chunk_type, data))
            offset += 12 + length
        self.assertEqual(offset, len(payload))
        ihdr = chunks[0][1]
        self.assertEqual(struct.unpack(">II", ihdr[:8]), candidate.CANVAS_PX)
        self.assertEqual((ihdr[8], ihdr[9], ihdr[12]), (8, 2, 0))
        self.assertEqual(sum(chunk_type == b"caBX" for chunk_type, _ in chunks), 1)
        self.assertIn(b"OpenAI", payload)
        self.assertIn(b"trainedAlgorithmicMedia", payload)
        self.assertIn(b"c2pa.created", payload)

    def test_exact_candidate_is_now_the_active_slide_06_contract(self) -> None:
        record = json.loads(RECORD.read_text(encoding="utf-8"))
        summary = candidate.safe_size_slide_followup_summary(
            candidate.plan_size_slide_followup()
        )
        self.assertEqual(record["status"], "CANDIDATE_NOT_ACTIVE")
        self.assertEqual(record["template"]["sha256"], summary["template_sha256"])
        self.assertEqual(record["layout"]["card_count"], summary["card_count"])
        self.assertEqual(record["layout"]["status_rect"], list(candidate.STATUS_RECT))
        self.assertEqual(
            record["semantic_profiles"]["status_rect"],
            list(candidate.STATUS_SEMANTIC_RECT),
        )
        project = json.loads(PROJECT.read_text(encoding="utf-8"))
        active = next(slide for slide in project["slides"] if slide["id"] == "06")
        self.assertEqual(active["template"], record["template"]["relative_path"])
        self.assertEqual(active["qa_text_regions"], [
            list(candidate.TITLE_RECT),
            list(candidate.STATUS_RECT),
        ])
        self.assertEqual(
            active["adaptive_glass_rects"],
            [list(card.rect) for card in candidate.plan_size_slide_followup().cards],
        )
        desktop = project["desktop_semantic_profiles"]["06"]
        mobile = project["mobile_reflow_profiles"]["06"]
        self.assertTrue(desktop["template_clean_plate"])
        self.assertEqual(
            [zone["rect"] for zone in desktop["zones"]],
            [
                list(candidate.TITLE_SEMANTIC_RECT),
                list(candidate.STATUS_SEMANTIC_RECT),
            ],
        )
        self.assertEqual(
            [zone["rect"] for zone in mobile["zones"]],
            [
                list(candidate.TITLE_SEMANTIC_RECT),
                list(candidate.STATUS_SEMANTIC_RECT),
            ],
        )
        self.assertFalse(record["scope"]["changes_applied"])
        self.assertFalse(record["scope"]["preview_executed"])

    def test_active_renderer_uses_exact_layout_and_no_identity_fallback_copy(self) -> None:
        source = PROJECT_GENERATOR.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(PROJECT_GENERATOR))
        node = next(
            item
            for item in tree.body
            if isinstance(item, ast.FunctionDef) and item.name == "render_sizes_hmos"
        )
        function_source = ast.get_source_segment(source, node)
        self.assertIsNotNone(function_source)
        assert function_source is not None
        self.assertIn(
            "size_slide_followup_candidate.plan_size_slide_followup",
            function_source,
        )
        self.assertIn(
            "size_slide_followup_candidate.EXPECTED_TEMPLATE_SHA256",
            function_source,
        )
        for forbidden in (
            "article_text",
            "seller_article",
            "wb_article",
            "sku_id",
            "variant_code",
            "barcode",
            "lifecycle",
            "Артикул уточняется",
            "Планируется",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, function_source)

    def test_candidate_module_has_no_file_pixel_process_network_or_render_effects(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"), filename=str(SOURCE))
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
            "open",
            "read_text",
            "read_bytes",
            "write_text",
            "write_bytes",
            "mkdir",
            "unlink",
            "run",
            "Popen",
            "urlopen",
            "load_rgb",
            "imread",
            "render",
        }
        self.assertFalse(forbidden & called_names)
        self.assertFalse(forbidden & called_attributes)


if __name__ == "__main__":
    unittest.main()
