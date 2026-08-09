from __future__ import annotations

import sys
import inspect
import tempfile
import unittest
from pathlib import Path
from unittest import mock


RUNTIME_SOURCE = Path(__file__).resolve().parents[1] / "runtime"
sys.path.insert(0, str(RUNTIME_SOURCE))

import card_approval_editor  # noqa: E402
import hero_approval_editor  # noqa: E402
import runtime_config  # noqa: E402


class ApprovalRuntimeTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.runtime_root = (Path(self.temporary.name) / "runtime").resolve()
        self.output_root = self.runtime_root / "project_output_preview"
        self.output_root.mkdir(parents=True)
        (self.output_root / "CATALOG_DIVERSITY_CENTER.json").write_text(
            "{}", encoding="utf-8"
        )

    def test_requested_output_is_relative_child_of_runtime_root(self) -> None:
        selected = hero_approval_editor._find_output_root(
            self.runtime_root, "project_output_preview"
        )
        self.assertEqual(selected, self.output_root)

    def test_absolute_requested_output_is_rejected(self) -> None:
        with self.assertRaises(runtime_config.ConfigurationError):
            hero_approval_editor._find_output_root(
                self.runtime_root, self.output_root
            )

    def test_requested_output_cannot_escape_runtime_root(self) -> None:
        with self.assertRaises(runtime_config.ConfigurationError):
            hero_approval_editor._find_output_root(
                self.runtime_root, "../outside"
            )

    def test_hero_direct_cli_routes_state_to_runtime_root(self) -> None:
        argv = [
            "hero_approval_editor.py",
            "--runtime-root",
            str(self.runtime_root),
            "--output",
            "project_output_preview",
            "--refresh",
        ]
        with (
            mock.patch.object(sys, "argv", argv),
            mock.patch.object(
                hero_approval_editor,
                "refresh_approval_outputs",
                return_value={"status": "TEST"},
            ) as refresh,
            mock.patch("builtins.print"),
        ):
            with self.assertRaises(runtime_config.ConfigurationError):
                hero_approval_editor.main()
        refresh.assert_not_called()

    def test_card_direct_cli_routes_state_to_runtime_root(self) -> None:
        argv = [
            "card_approval_editor.py",
            "--runtime-root",
            str(self.runtime_root),
            "--output",
            "project_output_preview",
            "--refresh",
        ]
        with (
            mock.patch.object(sys, "argv", argv),
            mock.patch.object(
                card_approval_editor,
                "refresh_card_approval_outputs",
                return_value={"status": "TEST"},
            ) as refresh,
            mock.patch("builtins.print"),
        ):
            with self.assertRaises(runtime_config.ConfigurationError):
                card_approval_editor.main()
        refresh.assert_not_called()

    def test_state_writers_are_blocked_without_creating_files(self) -> None:
        with mock.patch.dict(
            "os.environ",
            {runtime_config.RUNTIME_ROOT_ENV: str(self.runtime_root)},
            clear=False,
        ):
            with self.assertRaises(runtime_config.ConfigurationError):
                hero_approval_editor.set_automatic(None, "synthetic")
            with self.assertRaises(runtime_config.ConfigurationError):
                card_approval_editor.clear_decision(None, "synthetic", "01")
        self.assertFalse((self.runtime_root / "hero_selections.json").exists())
        self.assertFalse((self.runtime_root / "card_approvals.json").exists())

    def test_refresh_is_locked_before_cleanup_and_future_output_is_contained(self) -> None:
        for function in (
            hero_approval_editor.refresh_approval_outputs,
            card_approval_editor.refresh_card_approval_outputs,
        ):
            with self.subTest(function=function.__name__):
                source = inspect.getsource(function)
                self.assertLess(
                    source.index("enforce_stabilization_execution_lock"),
                    source.index("shutil.rmtree"),
                )
                self.assertIn("require_contained_path", source)
                with self.assertRaises(runtime_config.ConfigurationError):
                    function(self.runtime_root, self.runtime_root.parent / "outside")

    def test_source_directory_is_not_a_valid_state_root(self) -> None:
        with self.assertRaises(runtime_config.ConfigurationError):
            hero_approval_editor.set_automatic(
                hero_approval_editor.ROOT, "synthetic"
            )
        with self.assertRaises(runtime_config.ConfigurationError):
            card_approval_editor.clear_decision(
                card_approval_editor.ROOT, "synthetic", "01"
            )


if __name__ == "__main__":
    unittest.main()
