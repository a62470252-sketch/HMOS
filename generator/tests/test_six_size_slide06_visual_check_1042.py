from __future__ import annotations

import ast
from pathlib import Path
import sys
import unittest


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
SOURCE = RUNTIME / "six_size_slide06_visual_check_1042.py"
sys.path.insert(0, str(RUNTIME))

import six_size_slide06_visual_check_1042 as subject  # noqa: E402


class SixSizeSlide06VisualCheck1042Tests(unittest.TestCase):
    def test_scope_is_exactly_six_size_slide_outputs(self) -> None:
        self.assertEqual(
            subject.EXPECTED_VARIANTS,
            (
                ("06-28x35", "28×35", "КИ1042(28х35)"),
                ("06-35x44", "35×44", "КИ1042(35х44)"),
                ("06-44x55", "44×55", "КИ1042(44х55)"),
                ("06-55x70", "55×70", "КИ1042(55х70)"),
                ("06-80x100", "80×100", "КИ1042(80х100)"),
                ("06-100x120", "100×120", "КИ1042(100х120)"),
            ),
        )
        self.assertEqual(subject.EXPECTED_ARTWORK_ID, "1042")
        self.assertNotIn("controlled-stage-1-1042-v1", str(subject.RUNTIME_ROOT))

    def test_only_explicit_non_artwork_inputs_are_hash_bound(self) -> None:
        self.assertEqual(
            set(subject.EXPECTED_HASHES),
            {
                subject.DECISION,
                subject.PROJECT_BASE,
                subject.PRODUCT_DATA,
                subject.PROJECT_GENERATOR,
                subject.RUNTIME_CONFIG,
                subject.TEMPLATE,
                subject.MARKETPLACE_APPROVAL,
                subject.SIZE_ARTICLE_APPROVAL,
                subject.APPROVED_REGISTRY,
            },
        )
        paths = "\n".join(str(path).casefold() for path in subject.EXPECTED_HASHES)
        self.assertNotIn("фото банк", paths)
        self.assertNotIn("photobank", paths)
        self.assertNotIn("source_locator", paths)

    def test_executor_does_not_import_artwork_source_or_worker_modules(self) -> None:
        tree = ast.parse(SOURCE.read_text(encoding="utf-8"), filename=str(SOURCE))
        imports = {
            alias.name
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        imports.update(
            node.module or ""
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom)
        )
        self.assertFalse(
            imports
            & {
                "hero",
                "shared_artwork_source_locator",
                "generator_source_integration",
                "batch_source_stage_preflight",
                "multiprocessing",
                "subprocess",
            }
        )

    def test_ordinary_execution_lock_is_not_modified(self) -> None:
        self.assertEqual(
            subject.EXPECTED_HASHES[subject.RUNTIME_CONFIG],
            "2ee7a780caab18d0862dcb9df649e1e896d60b5284b0203ffd0223d90a96cd66",
        )


if __name__ == "__main__":
    unittest.main()
