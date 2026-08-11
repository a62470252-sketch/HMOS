from __future__ import annotations

import json
import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from contextlib import redirect_stderr


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
sys.path.insert(0, str(RUNTIME))

import runtime_config  # noqa: E402


class ConfigContractTests(unittest.TestCase):
    def write_json(self, path: Path, value: object) -> Path:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")
        return path

    def test_cli_precedes_environment_and_default(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            default = self.write_json(root / "default.json", {"source": "default"})
            env = self.write_json(root / "env.json", {"source": "environment"})
            cli = self.write_json(root / "cli.json", {"source": "cli"})
            with patch.dict(os.environ, {"HOLSTORY_TEST_CONFIG": str(env)}, clear=False):
                selection = runtime_config.select_config(
                    name="test",
                    source_root=root,
                    explicit=cli,
                    environment_name="HOLSTORY_TEST_CONFIG",
                    default_name=default.name,
                    required=True,
                )
            self.assertEqual(selection.path, cli.resolve())
            self.assertEqual(selection.source, "cli")

    def test_environment_precedes_default(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            self.write_json(root / "default.json", {})
            env = self.write_json(root / "env.json", {})
            with patch.dict(os.environ, {"HOLSTORY_TEST_CONFIG": str(env)}, clear=False):
                selection = runtime_config.select_config(
                    name="test",
                    source_root=root,
                    explicit=None,
                    environment_name="HOLSTORY_TEST_CONFIG",
                    default_name="default.json",
                    required=True,
                )
            self.assertEqual(selection.path, env.resolve())
            self.assertEqual(selection.source, "environment")

    def test_optional_default_can_be_absent_but_explicit_missing_fails(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            selection = runtime_config.select_config(
                name="optional",
                source_root=root,
                explicit=None,
                environment_name="HOLSTORY_TEST_OPTIONAL",
                default_name="missing.json",
                required=False,
            )
            self.assertIsNone(selection.path)
            self.assertEqual(selection.source, "absent")
            with self.assertRaises(runtime_config.ConfigurationError):
                runtime_config.select_config(
                    name="optional",
                    source_root=root,
                    explicit="explicit-missing.json",
                    environment_name="HOLSTORY_TEST_OPTIONAL",
                    default_name="missing.json",
                    required=False,
                )

    def test_invalid_json_error_does_not_echo_contents(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "invalid.json"
            sentinel = "DO_NOT_ECHO_THIS_VALUE"
            path.write_text('{"value": "' + sentinel + '",}', encoding="utf-8")
            selection = runtime_config.ConfigSelection("test", path, "cli")
            with self.assertRaises(runtime_config.ConfigurationError) as caught:
                runtime_config.load_json_object(selection)
            self.assertNotIn(sentinel, str(caught.exception))

    def test_visual_project_and_overlay_reject_duplicate_json_keys(self) -> None:
        sentinel = "SYNTHETIC-DUPLICATE-KEY-SENTINEL"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            for name in ("visual", "project", "project overlay"):
                with self.subTest(name=name):
                    path = root / f"{name.replace(' ', '-')}.json"
                    path.write_text(
                        '{"nested":{"'
                        + sentinel
                        + '":"first","'
                        + sentinel
                        + '":"second"}}',
                        encoding="utf-8",
                    )
                    selection = runtime_config.ConfigSelection(name, path, "cli")
                    with self.assertRaises(
                        runtime_config.ConfigurationError
                    ) as caught:
                        runtime_config.load_json_object(selection)
                    self.assertEqual(
                        str(caught.exception),
                        "configuration contains a duplicate JSON key",
                    )
                    self.assertNotIn(sentinel, str(caught.exception))
                    self.assertNotIn(str(path), str(caught.exception))

    def test_duplicate_key_cli_error_is_fixed_and_redacted(self) -> None:
        sentinel = "SYNTHETIC-DUPLICATE-CLI-SENTINEL"
        with tempfile.TemporaryDirectory() as raw:
            path = Path(raw) / "visual.json"
            path.write_text(
                '{"' + sentinel + '":1,"' + sentinel + '":2}',
                encoding="utf-8",
            )
            selection = runtime_config.ConfigSelection("visual", path, "cli")

            def failing_main() -> None:
                runtime_config.load_json_object(selection)

            stderr = io.StringIO()
            with redirect_stderr(stderr):
                result = runtime_config.run_cli_safely(failing_main)
            self.assertEqual(result, 2)
            self.assertEqual(
                stderr.getvalue().strip(),
                "Configuration error: configuration contains a duplicate JSON key",
            )
            self.assertNotIn(sentinel, stderr.getvalue())
            self.assertNotIn(str(path), stderr.getvalue())

    def test_overlay_is_operational_only(self) -> None:
        base = {
            "repository_root": "old",
            "slides": [{"id": "01"}],
            "production_canvas": [1200, 1600],
        }
        result = runtime_config.apply_project_overlay(
            base,
            {"repository_root": "new", "input_directory": "input"},
        )
        self.assertEqual(result["repository_root"], "new")
        self.assertEqual(result["slides"], base["slides"])
        with self.assertRaises(runtime_config.ConfigurationError):
            runtime_config.apply_project_overlay(base, {"slides": []})
        with self.assertRaises(runtime_config.ConfigurationError):
            runtime_config.apply_project_overlay(base, {"size_variant_sources": []})

    def test_legacy_sources_are_blocked(self) -> None:
        current = {
            "production_canvas": [1200, 1600],
            "size_variant_sources": [],
            "artwork_format_overrides": {},
        }
        runtime_config.validate_current_authority(current)
        with self.assertRaises(runtime_config.ConfigurationError):
            runtime_config.validate_current_authority(
                {
                    "production_canvas": [1200, 1600],
                    "size_variant_sources": [{"id": "legacy"}],
                    "artwork_format_overrides": {},
                }
            )
        for overrides in (["SYNTHETIC"], {"SYNTHETIC": "vertical"}):
            with self.subTest(overrides_type=type(overrides).__name__):
                with self.assertRaises(runtime_config.ConfigurationError):
                    runtime_config.validate_current_authority(
                        {
                            "production_canvas": [1200, 1600],
                            "size_variant_sources": [],
                            "artwork_format_overrides": overrides,
                        }
                    )

    def test_stabilization_allows_validation_only(self) -> None:
        runtime_config.enforce_stabilization_execution_lock(
            validate_config_only=True
        )
        with self.assertRaises(runtime_config.ConfigurationError):
            runtime_config.enforce_stabilization_execution_lock(
                validate_config_only=False
            )

    def test_safe_cli_does_not_print_chained_value(self) -> None:
        sentinel = "DO_NOT_PRINT_SYNTHETIC_CONFIG_VALUE"

        def failing_main() -> None:
            try:
                raise ValueError(sentinel)
            except ValueError as exc:
                raise runtime_config.ConfigurationError(
                    "visual configuration failed validation"
                ) from exc

        stderr = io.StringIO()
        with redirect_stderr(stderr):
            result = runtime_config.run_cli_safely(failing_main)
        self.assertEqual(result, 2)
        self.assertNotIn(sentinel, stderr.getvalue())
        self.assertIn("failed validation", stderr.getvalue())

    def test_repository_children_cannot_escape(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw) / "repository"
            root.mkdir()
            expected = runtime_config.resolve_contained_child(
                root, "approved/reference", "approved_reference_directory"
            )
            self.assertEqual(expected, (root / "approved/reference").resolve())
            with self.assertRaises(runtime_config.ConfigurationError):
                runtime_config.resolve_contained_child(
                    root, "../escape", "approved_reference_directory"
                )
            with self.assertRaises(runtime_config.ConfigurationError):
                runtime_config.resolve_contained_child(
                    root, root.resolve(), "approved_reference_directory"
                )

    def test_runtime_resolution_is_anchored_and_does_not_create_directory(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            source = Path(raw) / "source"
            source.mkdir()
            selected, selection_source = runtime_config.select_runtime_root(
                source_root=source,
                explicit=".runtime/local-runtime",
            )
            self.assertEqual(selected, (source / ".runtime/local-runtime").resolve())
            self.assertEqual(selection_source, "cli")
            self.assertFalse(selected.exists())
            with self.assertRaises(runtime_config.ConfigurationError):
                runtime_config.select_runtime_root(source_root=source, explicit=".")
            with self.assertRaises(runtime_config.ConfigurationError):
                runtime_config.select_runtime_root(
                    source_root=source, explicit="tracked-subdirectory"
                )
            safe_nested, _ = runtime_config.select_runtime_root(
                source_root=source, explicit=".runtime/nested"
            )
            self.assertEqual(safe_nested, (source / ".runtime/nested").resolve())
            with self.assertRaises(runtime_config.ConfigurationError):
                runtime_config.select_runtime_root(
                    source_root=source, explicit=Path(source.anchor)
                )
            with self.assertRaises(runtime_config.ConfigurationError):
                runtime_config.select_runtime_root(
                    source_root=source, explicit=source.parent
                )

    def test_runtime_root_cannot_target_a_tracked_worktree_sibling(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            repository = Path(raw) / "repository"
            source = repository / "generator" / "runtime"
            rescue = repository / "stabilization" / "rescue"
            source.mkdir(parents=True)
            rescue.mkdir(parents=True)
            (repository / ".git").write_text("synthetic worktree marker", encoding="utf-8")
            with self.assertRaises(runtime_config.ConfigurationError):
                runtime_config.select_runtime_root(
                    source_root=source,
                    explicit=rescue,
                )
            safe, _ = runtime_config.select_runtime_root(
                source_root=source,
                explicit=source / ".runtime" / "local",
            )
            self.assertEqual(safe, (source / ".runtime" / "local").resolve())

    def test_runtime_children_cannot_escape(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            runtime_root = Path(raw) / "runtime"
            runtime_root.mkdir()
            expected = runtime_config.resolve_contained_child(
                runtime_root, "output/preview", "output_directory_preview"
            )
            self.assertEqual(expected, (runtime_root / "output/preview").resolve())
            with self.assertRaises(runtime_config.ConfigurationError):
                runtime_config.resolve_contained_child(
                    runtime_root, "../outside", "output_directory_preview"
                )
            with self.assertRaises(runtime_config.ConfigurationError):
                runtime_config.resolve_contained_child(
                    runtime_root, ".", "output_directory_preview"
                )
            contained = runtime_config.require_contained_path(
                runtime_root,
                runtime_root / "preview",
                "approval output",
            )
            self.assertEqual(contained, (runtime_root / "preview").resolve())
            for unsafe in (runtime_root, runtime_root.parent / "outside"):
                with self.assertRaises(runtime_config.ConfigurationError):
                    runtime_config.require_contained_path(
                        runtime_root,
                        unsafe,
                        "approval output",
                    )

    def test_project_validator_checks_nested_paths_and_names_without_writes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            runtime_root = root / "runtime"
            source_root = root / "source"
            repository = root / "repository"
            references = repository / "approved"
            for directory in (runtime_root, source_root, references):
                directory.mkdir(parents=True)
            project = {
                "approved_reference_directory": "approved",
                "product_registry": "registry/synthetic.xlsx",
                "input_directory": "input",
                "output_directory_preview": "preview",
                "output_directory_release": "release",
                "release_readiness": {"ready_directory": "ready"},
                "catalog_diversity": {
                    "variant_directory": "variants",
                    "candidates": [{"code": "candidate-01"}],
                },
                "slides": [
                    {
                        "id": "01",
                        "name": "Hero",
                        "enabled": True,
                        "template": "hero.png",
                        "template_scope": "approved",
                        "format_variants": {
                            "vertical": {"template": "vertical.png"}
                        },
                    }
                ],
            }
            runtime_config.validate_project_path_contract(
                project=project,
                runtime_root=runtime_root,
                source_root=source_root,
                repository_root=repository,
                approved_references=references,
            )
            self.assertEqual(list(runtime_root.iterdir()), [])
            for key_path, bad_value in (
                (("release_readiness", "ready_directory"), "../escape"),
                (("catalog_diversity", "variant_directory"), "../escape"),
                (("slides", 0, "name"), "../escape"),
                (("slides", 0, "template"), "../escape"),
            ):
                with self.subTest(key_path=key_path):
                    candidate = json.loads(json.dumps(project))
                    target = candidate
                    for part in key_path[:-1]:
                        target = target[part]
                    target[key_path[-1]] = bad_value
                    with self.assertRaises(runtime_config.ConfigurationError):
                        runtime_config.validate_project_path_contract(
                            project=candidate,
                            runtime_root=runtime_root,
                            source_root=source_root,
                            repository_root=repository,
                            approved_references=references,
                        )

    def test_metadata_has_hash_and_source_but_no_path_or_values(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            path = self.write_json(Path(raw) / "config.json", {"private": "placeholder"})
            metadata = runtime_config.selection_metadata(
                runtime_config.ConfigSelection("test", path, "cli")
            )
            self.assertEqual(set(metadata), {"source", "sha256"})
            self.assertEqual(metadata["source"], "cli")
            self.assertEqual(len(str(metadata["sha256"])), 64)
            self.assertNotIn(str(path), json.dumps(metadata))
            self.assertNotIn("placeholder", json.dumps(metadata))

    def test_filename_components_preserve_unicode_and_block_traversal(self) -> None:
        valid = "06_Размер_30х40"
        self.assertEqual(
            runtime_config.safe_filename_component(valid, "slide name"), valid
        )
        for unsafe in (
            "",
            ".",
            "..",
            "../escape",
            "folder/file",
            "folder\\file",
            "drive:name",
            "trailing.",
            "trailing ",
            "line\nbreak",
        ):
            with self.subTest(value=unsafe):
                with self.assertRaises(runtime_config.ConfigurationError):
                    runtime_config.safe_filename_component(unsafe, "slide name")


if __name__ == "__main__":
    unittest.main()
