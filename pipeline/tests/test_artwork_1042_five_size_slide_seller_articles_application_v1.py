from __future__ import annotations

import ast
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[2]
SOURCE = (
    ROOT
    / "pipeline"
    / "verify_artwork_1042_five_size_slide_seller_articles_application_v1.py"
)
RECORD = (
    ROOT
    / "pipeline"
    / "artwork_1042_five_size_slide_seller_articles_application_v1.json"
)
SPEC = importlib.util.spec_from_file_location("five_size_article_application", SOURCE)
assert SPEC is not None and SPEC.loader is not None
verification = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verification)


class FiveSizeSlideSellerArticleApplicationTests(unittest.TestCase):
    def test_exact_application_passes(self) -> None:
        self.assertEqual(
            verification.verify_five_size_slide_seller_article_application(),
            {
                "status": "PASS_NO_RENDER_APPLICATION_VERIFIED",
                "artwork_id": "1042",
                "new_binding_count": 5,
                "total_size_binding_count": 6,
                "source_pixels_read": False,
                "preview_executed": False,
                "render_executed": False,
                "outputs_written": False,
                "execution_unlocked": False,
                "push_executed": False,
            },
        )

    def test_cross_size_mutation_fails_one_fixed_code(self) -> None:
        record = json.loads(RECORD.read_text(encoding="utf-8"))
        record["applied_bindings"][0]["seller_article"] = "КИ1042(44х55)"
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "application.json"
            path.write_text(json.dumps(record), encoding="utf-8")
            with self.assertRaises(
                verification.FiveSizeSlideSellerArticleApplicationError
            ) as raised:
                verification.verify_five_size_slide_seller_article_application(
                    ROOT,
                    path,
                )
        self.assertEqual(raised.exception.code, "FSSA001_APPLICATION_INVALID")

    def test_verifier_has_no_image_decode_render_write_or_network_calls(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"), filename=str(SOURCE))
        imports = {
            alias.name.split(".", 1)[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        imports.update(
            (node.module or "").split(".", 1)[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
        )
        self.assertTrue(
            imports
            <= {
                "__future__",
                "ast",
                "hashlib",
                "importlib",
                "json",
                "pathlib",
                "typing",
            }
        )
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
                "write_text",
                "write_bytes",
                "mkdir",
                "unlink",
                "run",
                "Popen",
                "urlopen",
                "imread",
                "load_rgb",
                "render",
            }
        )


if __name__ == "__main__":
    unittest.main()
