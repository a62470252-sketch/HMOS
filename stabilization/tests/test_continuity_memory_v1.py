from __future__ import annotations

import ast
from contextlib import redirect_stderr
import hashlib
import io
from pathlib import Path
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock


PROJECT_ROOT = Path(__file__).resolve().parents[2]
STABILIZATION_ROOT = PROJECT_ROOT / "stabilization"
sys.path.insert(0, str(STABILIZATION_ROOT))

import verify_continuity_memory_v1 as memory  # noqa: E402


class ContinuityMemoryTests(unittest.TestCase):
    def _fixture(self, parent: Path) -> Path:
        target = parent / "view"
        target.mkdir()
        for name in (
            "AGENTS.md",
            "START_HERE.md",
            "CURRENT_STATE.md",
            "DATA_SOURCES.md",
            "CHANGELOG.md",
        ):
            shutil.copy2(PROJECT_ROOT / name, target / name)
        shutil.copytree(PROJECT_ROOT / "decisions", target / "decisions")
        stabilization = target / "stabilization"
        stabilization.mkdir()
        for source in (PROJECT_ROOT / "stabilization").glob("*.md"):
            shutil.copy2(source, stabilization / source.name)
        return target

    @staticmethod
    def _snapshot(root: Path) -> dict[str, str]:
        return {
            path.relative_to(root).as_posix(): hashlib.sha256(
                path.read_bytes()
            ).hexdigest()
            for path in root.rglob("*")
            if path.is_file()
        }

    def test_current_candidate_passes_without_writing(self) -> None:
        before = self._snapshot(PROJECT_ROOT)
        result = memory.validate_continuity_memory(PROJECT_ROOT)
        after = self._snapshot(PROJECT_ROOT)
        expected_decisions = len(
            [
                path
                for path in (PROJECT_ROOT / "decisions").glob("*.md")
                if path.name != "README.md"
            ]
        )
        report_names = [
            path.name
            for path in (PROJECT_ROOT / "stabilization").glob("PHASE_*.md")
        ]
        expected_latest_phase = max(
            memory._report_endpoint(name) for name in report_names
        )
        self.assertEqual(before, after)
        self.assertEqual(result["status"], "PASS_NO_WRITE")
        self.assertEqual(result["decision_count"], expected_decisions)
        self.assertEqual(result["stabilization_report_count"], len(report_names))
        self.assertEqual(result["latest_phase"], expected_latest_phase)
        self.assertEqual(
            result["security_scanned_document_count"],
            len(memory.ACTIVE_SECURITY_DOCUMENTS) + expected_decisions,
        )
        self.assertFalse(result["mutation_allowed"])
        self.assertFalse(result["release_allowed"])

    def test_missing_required_document_fails_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            (root / "START_HERE.md").unlink()
            with self.assertRaises(memory.ContinuityError) as caught:
                memory.validate_continuity_memory(root)
        self.assertEqual(caught.exception.code, memory.DOCUMENT_INVALID)

    def test_invalid_utf8_nul_trailing_space_and_missing_newline_fail(self) -> None:
        mutations = (
            b"\xff\xfe",
            b"# safe\x00value\n",
            b"# safe  \n",
            b"# safe",
        )
        for content in mutations:
            with self.subTest(length=len(content)), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                (root / "CURRENT_STATE.md").write_bytes(content)
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.DOCUMENT_INVALID)

    def test_decision_index_missing_duplicate_and_invalid_status_fail(self) -> None:
        mutations = ("unindexed", "duplicate", "status")
        for mutation in mutations:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                index = root / "decisions" / "README.md"
                if mutation == "unindexed":
                    (root / "decisions" / "2026-08-10-synthetic-check.md").write_text(
                        "# Decision: synthetic\n\nDate: 2026-08-10\nStatus: `ACCEPTED`\n\n## Decision\n\nSynthetic.\n",
                        encoding="utf-8",
                    )
                elif mutation == "duplicate":
                    entry = "- `2026-08-09-product-data-authority.md`\n"
                    index.write_text(
                        index.read_text(encoding="utf-8") + entry,
                        encoding="utf-8",
                    )
                else:
                    decision = root / "decisions" / "2026-08-09-product-data-authority.md"
                    decision.write_text(
                        decision.read_text(encoding="utf-8").replace(
                            "Status: `ACCEPTED`", "Status: `DRAFT`", 1
                        ),
                        encoding="utf-8",
                    )
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.DECISION_INDEX_INVALID)

    def test_accepted_contract_requires_candidate_implementation_state(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            decision = root / "decisions" / "2026-08-10-selective-integration-gate.md"
            decision.write_text(
                decision.read_text(encoding="utf-8").replace(
                    "Implementation state: `CANDIDATE / INDEPENDENT_REVIEW_PENDING`<br>\n",
                    "",
                    1,
                ),
                encoding="utf-8",
            )
            with self.assertRaises(memory.ContinuityError) as caught:
                memory.validate_continuity_memory(root)
        self.assertEqual(caught.exception.code, memory.DECISION_INDEX_INVALID)

    def test_report_index_and_latest_status_must_agree(self) -> None:
        mutations = ("unindexed", "missing_reference", "stale_status")
        for mutation in mutations:
            with self.subTest(mutation=mutation), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                readme = root / "stabilization" / "README.md"
                if mutation == "unindexed":
                    (root / "stabilization" / "PHASE_99_SYNTHETIC_2026-08-10.md").write_text(
                        "# Phase 99 — synthetic\n",
                        encoding="utf-8",
                    )
                    expected = memory.REPORT_INDEX_INVALID
                elif mutation == "missing_reference":
                    readme.write_text(
                        readme.read_text(encoding="utf-8").replace(
                            "- `PHASE_1_BASELINE_2026-08-09.md` —", "- omitted —", 1
                        ),
                        encoding="utf-8",
                    )
                    expected = memory.REPORT_INDEX_INVALID
                else:
                    text = readme.read_text(encoding="utf-8")
                    status = re.search(
                        r"PHASE_(\d+)_[A-Z0-9_]+\s*/\s*RELEASE_BLOCKED",
                        text,
                    )
                    self.assertIsNotNone(status)
                    assert status is not None
                    stale = str(int(status.group(1)) - 1)
                    readme.write_text(
                        text[: status.start(1)]
                        + stale
                        + text[status.end(1) :],
                        encoding="utf-8",
                    )
                    expected = memory.STATE_CONSISTENCY_INVALID
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, expected)

    def test_required_reading_order_and_authority_facts_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            start = root / "START_HERE.md"
            text = start.read_text(encoding="utf-8")
            start.write_text(
                text.replace("`AGENTS.md`", "`TEMP.md`", 1).replace(
                    "`DATA_SOURCES.md`", "`AGENTS.md`", 1
                ).replace("`TEMP.md`", "`DATA_SOURCES.md`", 1),
                encoding="utf-8",
            )
            with self.assertRaises(memory.ContinuityError) as caught:
                memory.validate_continuity_memory(root)
            self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            decision = root / "decisions" / "2026-08-09-media-master-and-sku-package.md"
            decision.write_text(
                decision.read_text(encoding="utf-8").replace(
                    "15 × 16 = 240 Media Master assets",
                    "15 × 16 = 241 Media Master assets",
                    1,
                ),
                encoding="utf-8",
            )
            with self.assertRaises(memory.ContinuityError) as caught:
                memory.validate_continuity_memory(root)
            self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            current = root / "CURRENT_STATE.md"
            current.write_text(
                current.read_text(encoding="utf-8").replace(
                    "240 Media Master assets", "241 Media Master assets", 1
                ),
                encoding="utf-8",
            )
            with self.assertRaises(memory.ContinuityError) as caught:
                memory.validate_continuity_memory(root)
            self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_product_depth_correction_cannot_drift_back_to_1_7(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            current = root / "CURRENT_STATE.md"
            current.write_text(
                current.read_text(encoding="utf-8").replace(
                    "factual product depth is also exactly 1 cm",
                    "factual product depth is also exactly 1.7 cm",
                    1,
                ),
                encoding="utf-8",
            )
            with self.assertRaises(memory.ContinuityError) as caught:
                memory.validate_continuity_memory(root)
        self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

        with tempfile.TemporaryDirectory() as raw:
            root = self._fixture(Path(raw))
            decision = (
                root
                / "decisions"
                / "2026-08-11-product-depth-one-cm-correction.md"
            )
            decision.write_text(
                decision.read_text(encoding="utf-8").replace(
                    "`product_depth_cm = 1`",
                    "`product_depth_cm = 1.7`",
                    1,
                ),
                encoding="utf-8",
            )
            with self.assertRaises(memory.ContinuityError) as caught:
                memory.validate_continuity_memory(root)
        self.assertEqual(caught.exception.code, memory.STATE_CONSISTENCY_INVALID)

    def test_secret_like_and_machine_path_content_are_blocked_without_echo(self) -> None:
        markers = (
            "Z:" + "\\" + "Users" + "\\" + "SYNTHETIC" + "\\" + "private\n",
            "AK" + "IA" + "A" * 16 + "\n",
        )
        for marker in markers:
            with self.subTest(kind=len(marker)), tempfile.TemporaryDirectory() as raw:
                root = self._fixture(Path(raw))
                path = root / "CHANGELOG.md"
                path.write_text(
                    path.read_text(encoding="utf-8") + marker,
                    encoding="utf-8",
                )
                with self.assertRaises(memory.ContinuityError) as caught:
                    memory.validate_continuity_memory(root)
                self.assertEqual(caught.exception.code, memory.SECURITY_POLICY_INVALID)
                self.assertNotIn(marker.strip(), str(caught.exception))

    def test_cli_errors_are_value_free_and_traceback_free(self) -> None:
        sentinel = "DO_NOT_ECHO_CONTINUITY_SENTINEL"
        stderr = io.StringIO()
        with redirect_stderr(stderr):
            code = memory.main(["--unknown", sentinel])
        output = stderr.getvalue()
        self.assertEqual(code, 2)
        self.assertIn(memory.ARGUMENTS_INVALID, output)
        self.assertNotIn(sentinel, output)
        self.assertNotIn("Traceback", output)

        stderr = io.StringIO()
        with mock.patch.object(memory, "_main", side_effect=RuntimeError(sentinel)):
            with redirect_stderr(stderr):
                code = memory.main([])
        output = stderr.getvalue()
        self.assertEqual(code, 3)
        self.assertIn(memory.UNEXPECTED_FAILURE, output)
        self.assertNotIn(sentinel, output)
        self.assertNotIn("RuntimeError", output)
        self.assertNotIn("Traceback", output)

    def test_phase_range_endpoint_uses_the_end_of_the_range(self) -> None:
        self.assertEqual(
            memory._report_endpoint(
                "PHASE_6_8_NO_RENDER_PREFLIGHT_2026-08-10.md"
            ),
            8,
        )

    def test_module_ast_has_no_write_network_git_or_renderer_surface(self) -> None:
        source_path = STABILIZATION_ROOT / "verify_continuity_memory_v1.py"
        tree = ast.parse(
            source_path.read_text(encoding="utf-8"), filename=source_path.as_posix()
        )
        forbidden_imports = {
            "cv2",
            "numpy",
            "PIL",
            "requests",
            "urllib",
            "socket",
            "subprocess",
            "shutil",
            "git",
            "hero",
            "project_generator",
        }
        imported: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".", 1)[0])
        self.assertFalse(imported & forbidden_imports)
        forbidden_calls = {
            "write_text",
            "write_bytes",
            "mkdir",
            "unlink",
            "rmdir",
            "rename",
            "replace",
            "remove",
            "rmtree",
            "copy",
            "copy2",
            "move",
            "run",
            "Popen",
        }
        called = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertFalse(called & forbidden_calls)


if __name__ == "__main__":
    unittest.main()
