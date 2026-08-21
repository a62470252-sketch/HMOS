from __future__ import annotations

import ast
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


REPOSITORY = Path(__file__).resolve().parents[2]
SOURCE = (
    REPOSITORY
    / "pipeline"
    / "verify_artwork_1042_size_slide_activation_v1.py"
)
RECORD = (
    REPOSITORY
    / "pipeline"
    / "artwork_1042_size_slide_activation_v1.json"
)
SPEC = importlib.util.spec_from_file_location("size_slide_activation_v1", SOURCE)
assert SPEC is not None and SPEC.loader is not None
activation = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(activation)


class Artwork1042SizeSlideActivationTests(unittest.TestCase):
    def test_exact_active_contract_passes_without_render(self) -> None:
        result = activation.verify_size_slide_activation(REPOSITORY)
        self.assertEqual(
            result,
            {
                "status": "ACTIVE_NO_RENDER_VERIFIED",
                "slide_id": "06",
                "card_count": 6,
                "geometry_class": "EXACT_SKU_GEOMETRY",
                "identity_fallbacks_displayed": False,
                "execution_lock_closed": True,
                "corrected_preview_required": True,
                "source_artwork_pixels_read": False,
                "decode_executed": False,
                "preview_executed": False,
                "render_executed": False,
                "wb_action_executed": False,
                "release_executed": False,
                "push_executed": False,
            },
        )
        self.assertNotIn("C:\\", repr(result))
        self.assertNotIn("/Users/", repr(result))

    def test_record_preserves_preview_and_output_blocks(self) -> None:
        record = json.loads(RECORD.read_text(encoding="utf-8"))
        self.assertEqual(record["status"], "ACTIVE_NO_RENDER_VERIFIED")
        self.assertTrue(record["scope"]["changes_applied"])
        self.assertTrue(record["verification"]["execution_lock_closed"])
        self.assertTrue(record["verification"]["corrected_preview_required"])
        self.assertFalse(record["verification"]["visual_qa_closed"])
        for key in (
            "source_artwork_pixels_read",
            "decode_executed",
            "preview_executed",
            "render_executed",
            "fast_workers_executed",
            "wb_action_executed",
            "release_executed",
            "publication_executed",
            "push_executed",
        ):
            self.assertFalse(record["scope"][key])

    def test_mutated_record_fails_one_fixed_code(self) -> None:
        record = json.loads(RECORD.read_text(encoding="utf-8"))
        record["verification"]["visual_qa_closed"] = True
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "activation.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaises(activation.SizeSlideActivationError) as raised:
                activation.verify_size_slide_activation(REPOSITORY, path)
        self.assertEqual(raised.exception.code, "SSA001_ACTIVATION_INVALID")

    def test_verifier_has_no_write_decode_render_network_or_process_calls(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"), filename=str(SOURCE))
        called = {
            node.func.id
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        } | {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertFalse(
            called
            & {
                "open",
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
        )


if __name__ == "__main__":
    unittest.main()
