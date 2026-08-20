from __future__ import annotations

import ast
import copy
import dataclasses
from hashlib import sha256
import json
import os
from pathlib import Path
import pickle
import shutil
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
MODULE_PATH = RUNTIME / "shared_artwork_source_locator.py"
PROJECT_GENERATOR_PATH = RUNTIME / "project_generator.py"
EXAMPLE_PATH = (
    GENERATOR
    / "config"
    / "examples"
    / "shared_artwork_source_locator.example.json"
)
SCHEMA_PATH = GENERATOR / "config" / "shared_artwork_source_locator.schema.json"
DOC_PATH = GENERATOR / "config" / "SHARED_ARTWORK_SOURCE_LOCATOR.md"
GITIGNORE_PATH = GENERATOR.parent / ".gitignore"
sys.path.insert(0, str(RUNTIME))

import shared_artwork_source_authority as authority  # noqa: E402
import shared_artwork_source_locator as locator  # noqa: E402
from shared_artwork_source_test_support import (  # noqa: E402
    ARTWORK_ID,
    build_fixture,
    physical_plan,
    png_bytes,
    png_chunk,
    valid_catalog,
    write_json,
)


class AlwaysEqual:
    def __eq__(self, _other: object) -> bool:
        return True


class HostileDict(dict):
    def __eq__(self, _other: object) -> bool:
        return True


def assert_code(
    test_case: unittest.TestCase,
    code: str,
    callback: object,
) -> None:
    with test_case.assertRaises(locator.SharedArtworkSourceLocatorError) as caught:
        callback()  # type: ignore[operator]
    test_case.assertEqual(caught.exception.code, code)
    test_case.assertEqual(str(caught.exception), code)


def validated_fixture(
    root: Path,
    *,
    artwork_id: str = ARTWORK_ID,
) -> tuple[
    Path,
    Path,
    Path,
    dict[str, object],
    bytes,
    object,
    object,
]:
    repository, sources, locator_path, payload, content = build_fixture(
        root,
        artwork_id=artwork_id,
    )
    physical = physical_plan(artwork_id=artwork_id)
    identity = authority.plan_shared_artwork_identity(physical)
    plan = locator.validate_shared_artwork_source_locator(
        locator.select_shared_artwork_source_locator(locator_path),
        authority=identity,
        physical_format_plan=physical,
        repository_root=repository,
    )
    return (
        repository,
        sources,
        locator_path,
        payload,
        content,
        identity,
        plan,
    )


class SharedArtworkSourceLocatorTests(unittest.TestCase):
    def test_contract_example_schema_ignore_and_candidate_docs_are_exact(self) -> None:
        example = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        self.assertEqual(
            set(example),
            {"version", "artwork_id", "format_code", "source_root", "record"},
        )
        self.assertEqual(
            set(example["record"]),
            {"relative_path", "sha256", "width_px", "height_px", "role"},
        )
        self.assertEqual(example["record"]["role"], authority.SOURCE_ROLE)
        self.assertNotEqual(EXAMPLE_PATH.name, locator.LOCAL_LOCATOR_FILENAME)
        self.assertTrue(example["artwork_id"].startswith("<"))
        self.assertTrue(example["source_root"].startswith("<"))
        self.assertEqual(schema["additionalProperties"], False)
        self.assertEqual(
            schema["properties"]["record"]["additionalProperties"],
            False,
        )
        self.assertEqual(
            schema["properties"]["record"]["properties"]["width_px"]["maximum"],
            locator.MAX_SOURCE_DIMENSION_PX,
        )
        self.assertEqual(
            schema["properties"]["record"]["properties"]["height_px"]["maximum"],
            locator.MAX_SOURCE_DIMENSION_PX,
        )
        self.assertEqual(
            schema["properties"]["artwork_id"]["pattern"],
            r"\S",
        )
        self.assertEqual(
            schema["properties"]["source_root"]["pattern"],
            r"^\S(?:[\s\S]*\S)?$",
        )
        self.assertTrue(
            schema["properties"]["record"]["properties"]["relative_path"][
                "pattern"
            ].endswith(r"\.png$")
        )
        forbidden = {
            "size_cm",
            "sizes_cm",
            "selected_size",
            "selected_size_cm",
            "seller_article",
            "sku",
            "wb_article",
            "barcode",
            "group_profile_id",
            "slide_id",
        }
        self.assertTrue(forbidden.isdisjoint(example))
        self.assertTrue(forbidden.isdisjoint(example["record"]))
        ignore_lines = GITIGNORE_PATH.read_text(encoding="utf-8").splitlines()
        self.assertEqual(
            ignore_lines.count("**/shared_artwork_source_locator.local.json"),
            1,
        )
        docs = DOC_PATH.read_text(encoding="utf-8")
        self.assertIn("CANDIDATE_PREPARATION_ONLY", docs)
        self.assertIn("No real or private", docs)
        self.assertIn("imported by `project_generator.py`", docs)

    def test_selection_requires_exact_absolute_name_and_hides_path(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _, _ = build_fixture(root)
            selected = locator.select_shared_artwork_source_locator(locator_path)
            self.assertEqual(selected.source, "cli")
            self.assertNotIn(str(locator_path), repr(selected))
            with patch.dict(
                os.environ,
                {locator.LOCATOR_ENV: str(locator_path)},
                clear=False,
            ):
                from_env = locator.select_shared_artwork_source_locator(None)
            self.assertEqual(from_env.source, "environment")
            self.assertNotIn(str(locator_path), repr(from_env))
            wrong = locator_path.with_name("other.local.json")
            shutil.copyfile(locator_path, wrong)
            assert_code(
                self,
                locator.LOCATOR_FILENAME_INVALID,
                lambda: locator.select_shared_artwork_source_locator(wrong),
            )
            assert_code(
                self,
                locator.LOCATOR_FILENAME_INVALID,
                lambda: locator.select_shared_artwork_source_locator(
                    Path(locator.LOCAL_LOCATOR_FILENAME)
                ),
            )
        with patch.dict(os.environ, {locator.LOCATOR_ENV: ""}, clear=False):
            assert_code(
                self,
                locator.LOCATOR_SELECTION_REQUIRED,
                lambda: locator.select_shared_artwork_source_locator(None),
            )

    def test_locator_selection_rejects_symlink_or_counterfeit(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _, _ = build_fixture(root)
            link_dir = root / "link-config"
            link_dir.mkdir()
            link_path = link_dir / locator.LOCAL_LOCATOR_FILENAME
            try:
                link_path.symlink_to(locator_path)
            except OSError:
                link_path = None
            if link_path is not None:
                assert_code(
                    self,
                    locator.LOCATOR_UNAVAILABLE,
                    lambda: locator.select_shared_artwork_source_locator(link_path),
                )
            real_reparse_check = locator._is_reparse_point

            def reports_parent_reparse(path: Path, status: object = None) -> bool:
                if Path(path) == locator_path.parent:
                    return True
                return real_reparse_check(path, status)  # type: ignore[arg-type]

            with patch.object(
                locator,
                "_is_reparse_point",
                side_effect=reports_parent_reparse,
            ):
                assert_code(
                    self,
                    locator.LOCATOR_UNAVAILABLE,
                    lambda: locator.select_shared_artwork_source_locator(
                        locator_path
                    ),
                )
            counterfeit = object.__new__(
                locator.SharedArtworkSourceLocatorSelection
            )
            assert_code(
                self,
                locator.LOCATOR_SELECTION_REQUIRED,
                lambda: locator.validate_shared_artwork_source_locator(
                    counterfeit,
                    authority=authority.plan_shared_artwork_identity(physical_plan()),
                    physical_format_plan=physical_plan(),
                    repository_root=root,
                ),
            )

    def test_nonlocal_locator_paths_are_rejected_before_filesystem_access(self) -> None:
        filename = locator.LOCAL_LOCATOR_FILENAME
        lexical_cases = (
            rf"\\server\share\{filename}",
            rf"\\?\C:\private\{filename}",
            rf"\\.\C:\private\{filename}",
        )
        for value in lexical_cases:
            with self.subTest(value=value), patch.object(
                locator.os,
                "lstat",
                side_effect=AssertionError("filesystem access forbidden"),
            ):
                assert_code(
                    self,
                    locator.LOCATOR_FILENAME_INVALID,
                    lambda value=value: (
                        locator.select_shared_artwork_source_locator(value)
                    ),
                )
        with patch.object(
            locator,
            "_windows_drive_type",
            return_value=4,
        ), patch.object(
            locator.os,
            "lstat",
            side_effect=AssertionError("filesystem access forbidden"),
        ):
            assert_code(
                self,
                locator.LOCATOR_FILENAME_INVALID,
                lambda: locator.select_shared_artwork_source_locator(
                    rf"Z:\private\{filename}"
                ),
            )

    def test_selection_binds_exact_path_file_identity_and_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _, _ = build_fixture(root)
            physical = physical_plan()
            identity = authority.plan_shared_artwork_identity(physical)
            redirected = root / "other" / locator.LOCAL_LOCATOR_FILENAME
            redirected.parent.mkdir()
            shutil.copyfile(locator_path, redirected)
            selected = locator.select_shared_artwork_source_locator(locator_path)
            object.__setattr__(selected, "_path", redirected)
            assert_code(
                self,
                locator.LOCATOR_SELECTION_REQUIRED,
                lambda: locator.validate_shared_artwork_source_locator(
                    selected,
                    authority=identity,
                    physical_format_plan=physical,
                    repository_root=repository,
                ),
            )

            selected = locator.select_shared_artwork_source_locator(locator_path)
            locator_path.write_bytes(locator_path.read_bytes() + b" ")
            assert_code(
                self,
                locator.LOCATOR_JSON_INVALID,
                lambda: locator.validate_shared_artwork_source_locator(
                    selected,
                    authority=identity,
                    physical_format_plan=physical,
                    repository_root=repository,
                ),
            )

            selected = locator.select_shared_artwork_source_locator(redirected)
            object.__setattr__(selected, "_locator_bytes", b"{}")
            assert_code(
                self,
                locator.LOCATOR_SELECTION_REQUIRED,
                lambda: locator.validate_shared_artwork_source_locator(
                    selected,
                    authority=identity,
                    physical_format_plan=physical,
                    repository_root=repository,
                ),
            )

    def test_valid_plan_is_one_source_identity_safe_and_all_gates_false(self) -> None:
        sentinel = "SYNTHETIC-PRIVATE-ARTWORK-LOCATOR"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (
                _,
                sources,
                _,
                _,
                _,
                _,
                plan,
            ) = validated_fixture(root, artwork_id=sentinel)
            summary = locator.safe_shared_artwork_source_summary(plan)
            rendered = repr(plan) + repr(plan.handle) + repr(summary)
            self.assertEqual(summary["source_count"], 1)
            self.assertTrue(summary["exact_artwork_format_identity_matched"])
            self.assertTrue(summary["source_locator_validated"])
            self.assertFalse(summary["source_content_reviewed"])
            self.assertFalse(summary["source_provenance_approved"])
            self.assertFalse(summary["visual_qa_passed"])
            self.assertFalse(summary["decode_execution_allowed"])
            self.assertFalse(summary["render_execution_allowed"])
            self.assertFalse(summary["release_execution_allowed"])
            for secret in (
                sentinel,
                str(sources),
                plan.handle.source_sha256,
                plan._identity_commitment_sha256,
            ):
                self.assertNotIn(secret, rendered)

    def test_point_of_use_returns_exact_png_bytes_without_approval(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, _, _, expected, identity, plan = validated_fixture(root)
            physical = physical_plan()
            result = locator.read_verified_shared_artwork_source_bytes(
                plan.handle,
                authority=identity,
                physical_format_plan=physical,
            )
            self.assertEqual(result.content, expected)
            self.assertEqual(result.source_sha256, sha256(expected).hexdigest())
            self.assertEqual(result.source_extent_px, (17, 23))
            self.assertTrue(result.point_of_use_bytes_verified)
            self.assertFalse(result.source_content_reviewed)
            self.assertFalse(result.source_provenance_approved)
            self.assertFalse(result.visual_qa_passed)
            self.assertFalse(result.decode_execution_allowed)
            self.assertFalse(result.render_execution_allowed)
            self.assertFalse(result.release_execution_allowed)
            checked = locator.validate_verified_shared_artwork_source_payload(
                result,
                authority=identity,
                physical_format_plan=physical,
            )
            self.assertIsNot(checked, result)
            self.assertEqual(checked.content, expected)

    def test_locator_identity_and_catalog_selection_are_exact(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, payload, _ = build_fixture(root)
            selection = locator.select_shared_artwork_source_locator(locator_path)
            plan = locator.validate_shared_artwork_source_against_product_catalog(
                selection,
                product_catalog=valid_catalog(),
                repository_root=repository,
            )
            self.assertTrue(plan.exact_artwork_format_identity_matched)
            payload["artwork_id"] = f" {ARTWORK_ID} "
            write_json(locator_path, payload)
            assert_code(
                self,
                locator.PRODUCT_RECORD_UNAVAILABLE,
                lambda: locator.validate_shared_artwork_source_against_product_catalog(
                    locator.select_shared_artwork_source_locator(locator_path),
                    product_catalog=valid_catalog(),
                    repository_root=repository,
                ),
            )

    def test_format_mismatch_is_not_inferred_from_png_extent(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, payload, _ = build_fixture(root)
            payload["format_code"] = "HORIZONTAL"
            write_json(locator_path, payload)
            assert_code(
                self,
                locator.PRODUCT_RECORD_UNAVAILABLE,
                lambda: locator.validate_shared_artwork_source_against_product_catalog(
                    locator.select_shared_artwork_source_locator(locator_path),
                    product_catalog=valid_catalog(),
                    repository_root=repository,
                ),
            )

    def test_authority_from_another_artwork_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _, _ = build_fixture(root)
            wrong_physical = physical_plan(artwork_id="SYNTHETIC-OTHER")
            wrong_authority = authority.plan_shared_artwork_identity(wrong_physical)
            assert_code(
                self,
                locator.IDENTITY_MISMATCH,
                lambda: locator.validate_shared_artwork_source_locator(
                    locator.select_shared_artwork_source_locator(locator_path),
                    authority=wrong_authority,
                    physical_format_plan=wrong_physical,
                    repository_root=repository,
                ),
            )

    def test_locator_json_duplicate_keys_extra_fields_and_invalid_unicode_fail(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, payload, _ = build_fixture(root)
            locator_path.write_bytes(
                b'{"version":"1.0","version":"1.0"}'
            )
            assert_code(
                self,
                locator.LOCATOR_JSON_INVALID,
                lambda: locator.validate_shared_artwork_source_against_product_catalog(
                    locator.select_shared_artwork_source_locator(locator_path),
                    product_catalog=valid_catalog(),
                    repository_root=repository,
                ),
            )
            payload["extra"] = True
            write_json(locator_path, payload)
            assert_code(
                self,
                locator.LOCATOR_SCHEMA_INVALID,
                lambda: locator.validate_shared_artwork_source_against_product_catalog(
                    locator.select_shared_artwork_source_locator(locator_path),
                    product_catalog=valid_catalog(),
                    repository_root=repository,
                ),
            )

            locator_path.write_bytes(
                b'{"version":' + (b"9" * 5000) + b"}"
            )
            assert_code(
                self,
                locator.LOCATOR_JSON_INVALID,
                lambda: locator.validate_shared_artwork_source_against_product_catalog(
                    locator.select_shared_artwork_source_locator(locator_path),
                    product_catalog=valid_catalog(),
                    repository_root=repository,
                ),
            )
            payload.pop("extra")
            payload["artwork_id"] = "SYNTHETIC-\ud800"
            locator_path.write_text(
                json.dumps(payload, ensure_ascii=True),
                encoding="utf-8",
            )
            assert_code(
                self,
                locator.LOCATOR_SCHEMA_INVALID,
                lambda: locator.validate_shared_artwork_source_against_product_catalog(
                    locator.select_shared_artwork_source_locator(locator_path),
                    product_catalog=valid_catalog(),
                    repository_root=repository,
                ),
            )

    def test_source_root_must_be_absolute_external_marked_and_nonroot(self) -> None:
        cases = ("relative", "repository", "filesystem", "missing_marker", "bad_marker")
        for case in cases:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                repository, sources, locator_path, payload, _ = build_fixture(root)
                if case == "relative":
                    payload["source_root"] = "relative-root"
                    expected = locator.SOURCE_ROOT_INVALID
                elif case == "repository":
                    payload["source_root"] = str(repository.resolve())
                    expected = locator.SOURCE_ROOT_UNSAFE
                elif case == "filesystem":
                    payload["source_root"] = str(Path(sources.anchor))
                    expected = locator.SOURCE_ROOT_UNSAFE
                elif case == "missing_marker":
                    (sources / locator.CONTROLLED_ROOT_MARKER).unlink()
                    expected = locator.SOURCE_ROOT_UNSAFE
                else:
                    (sources / locator.CONTROLLED_ROOT_MARKER).write_bytes(b"WRONG\n")
                    expected = locator.SOURCE_ROOT_UNSAFE
                write_json(locator_path, payload)
                physical = physical_plan()
                identity = authority.plan_shared_artwork_identity(physical)
                assert_code(
                    self,
                    expected,
                    lambda: locator.validate_shared_artwork_source_locator(
                        locator.select_shared_artwork_source_locator(locator_path),
                        authority=identity,
                        physical_format_plan=physical,
                        repository_root=repository,
                    ),
                )

    def test_nonlocal_source_root_is_rejected_before_remote_access(self) -> None:
        for source_root in (
            r"\\server\share\controlled-source",
            r"Z:\controlled-source",
        ):
            with self.subTest(source_root=source_root), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                repository, _, locator_path, payload, _ = build_fixture(root)
                payload["source_root"] = source_root
                write_json(locator_path, payload)
                selected = locator.select_shared_artwork_source_locator(locator_path)
                physical = physical_plan()
                identity = authority.plan_shared_artwork_identity(physical)
                real_lstat = locator.os.lstat
                real_drive_type = locator._windows_drive_type

                def guarded_lstat(path: object) -> object:
                    rendered = os.fspath(path)
                    if rendered.startswith("\\\\") or rendered.upper().startswith(
                        "Z:\\"
                    ):
                        raise AssertionError("remote filesystem access forbidden")
                    return real_lstat(path)

                def drive_type(root_text: str) -> int:
                    if root_text.upper() == "Z:\\":
                        return 4
                    return real_drive_type(root_text)

                with patch.object(
                    locator.os,
                    "lstat",
                    side_effect=guarded_lstat,
                ), patch.object(
                    locator,
                    "_windows_drive_type",
                    side_effect=drive_type,
                ):
                    assert_code(
                        self,
                        locator.SOURCE_ROOT_INVALID,
                        lambda: locator.validate_shared_artwork_source_locator(
                            selected,
                            authority=identity,
                            physical_format_plan=physical,
                            repository_root=repository,
                        ),
                    )

    def test_reparse_root_marker_file_and_intermediate_are_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, payload, content = build_fixture(root)
            actual_marker = root / "actual-marker"
            actual_marker.write_bytes(locator.CONTROLLED_ROOT_MARKER_TEXT.encode())
            marker = sources / locator.CONTROLLED_ROOT_MARKER
            marker.unlink()
            try:
                marker.symlink_to(actual_marker)
            except OSError:
                marker = None
            if marker is not None:
                physical = physical_plan()
                assert_code(
                    self,
                    locator.SOURCE_ROOT_UNSAFE,
                    lambda: locator.validate_shared_artwork_source_locator(
                        locator.select_shared_artwork_source_locator(locator_path),
                        authority=authority.plan_shared_artwork_identity(physical),
                        physical_format_plan=physical,
                        repository_root=repository,
                    ),
                )

    def test_reparse_detection_is_deterministic_without_host_symlink_support(self) -> None:
        targets = ("root", "marker", "source")
        for target in targets:
            with self.subTest(target=target), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                repository, sources, locator_path, payload, _ = build_fixture(root)
                selected = locator.select_shared_artwork_source_locator(locator_path)
                physical = physical_plan()
                identity = authority.plan_shared_artwork_identity(physical)
                real_check = locator._is_reparse_point
                marker_path = sources / locator.CONTROLLED_ROOT_MARKER
                source_path = sources / payload["record"]["relative_path"]

                def reports_reparse(path: Path, status: object = None) -> bool:
                    candidate = Path(path)
                    if target == "root" and candidate == sources:
                        return True
                    if target == "marker" and candidate == marker_path:
                        return True
                    if target == "source" and candidate == source_path:
                        return True
                    return real_check(path, status)  # type: ignore[arg-type]

                expected = (
                    locator.SOURCE_ROOT_UNSAFE
                    if target in {"root", "marker"}
                    else locator.SOURCE_FILE_UNSAFE
                )
                with patch.object(
                    locator,
                    "_is_reparse_point",
                    side_effect=reports_reparse,
                ):
                    assert_code(
                        self,
                        expected,
                        lambda: locator.validate_shared_artwork_source_locator(
                            selected,
                            authority=identity,
                            physical_format_plan=physical,
                            repository_root=repository,
                        ),
                    )

    def test_repository_root_parameter_cannot_redefine_the_tracked_boundary(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _, _ = build_fixture(root)
            fake_repository = root / "fake-repository"
            fake_repository.mkdir()
            physical = physical_plan()
            assert_code(
                self,
                locator.REPOSITORY_ROOT_INVALID,
                lambda: locator.validate_shared_artwork_source_locator(
                    locator.select_shared_artwork_source_locator(locator_path),
                    authority=authority.plan_shared_artwork_identity(physical),
                    physical_format_plan=physical,
                    repository_root=fake_repository,
                ),
            )

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, payload, content = build_fixture(root)
            original = sources / payload["record"]["relative_path"]
            target = root / "external.png"
            target.write_bytes(content)
            original.unlink()
            try:
                original.symlink_to(target)
            except OSError:
                original = None
            if original is not None:
                physical = physical_plan()
                assert_code(
                    self,
                    locator.SOURCE_FILE_UNSAFE,
                    lambda: locator.validate_shared_artwork_source_locator(
                        locator.select_shared_artwork_source_locator(locator_path),
                        authority=authority.plan_shared_artwork_identity(physical),
                        physical_format_plan=physical,
                        repository_root=repository,
                    ),
                )

    def test_path_traversal_absolute_unsafe_name_and_non_png_are_rejected(self) -> None:
        cases = {
            "traversal": ("../outside.png", locator.SOURCE_PATH_INVALID),
            "absolute": (None, locator.SOURCE_PATH_INVALID),
            "reserved": ("CON.png", locator.SOURCE_PATH_INVALID),
            "non_png": ("shared-artwork.jpg", locator.SOURCE_FORMAT_UNSUPPORTED),
            "uppercase_png": (
                "shared-artwork.PNG",
                locator.SOURCE_FORMAT_UNSUPPORTED,
            ),
            "missing": ("missing.png", locator.SOURCE_FILE_UNAVAILABLE),
        }
        for case, (relative, expected) in cases.items():
            with self.subTest(case=case), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                repository, sources, locator_path, payload, content = build_fixture(root)
                if case == "absolute":
                    relative = str((sources / "shared-artwork.png").resolve())
                elif case in {"non_png", "uppercase_png"}:
                    (sources / relative).write_bytes(content)
                payload["record"]["relative_path"] = relative
                write_json(locator_path, payload)
                physical = physical_plan()
                assert_code(
                    self,
                    expected,
                    lambda: locator.validate_shared_artwork_source_locator(
                        locator.select_shared_artwork_source_locator(locator_path),
                        authority=authority.plan_shared_artwork_identity(physical),
                        physical_format_plan=physical,
                        repository_root=repository,
                    ),
                )

    def test_source_must_be_regular_file(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, payload, _ = build_fixture(root)
            directory = sources / "directory.png"
            directory.mkdir()
            payload["record"]["relative_path"] = directory.name
            write_json(locator_path, payload)
            physical = physical_plan()
            assert_code(
                self,
                locator.SOURCE_FILE_UNSAFE,
                lambda: locator.validate_shared_artwork_source_locator(
                    locator.select_shared_artwork_source_locator(locator_path),
                    authority=authority.plan_shared_artwork_identity(physical),
                    physical_format_plan=physical,
                    repository_root=repository,
                ),
            )

    def test_hash_extent_signature_crc_and_chunk_structure_are_verified(self) -> None:
        cases = (
            "hash",
            "extent",
            "signature",
            "crc",
            "missing_idat",
            "oversized_ihdr",
        )
        for case in cases:
            with self.subTest(case=case), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                repository, sources, locator_path, payload, content = build_fixture(root)
                source = sources / payload["record"]["relative_path"]
                if case == "hash":
                    payload["record"]["sha256"] = "0" * 64
                    expected = locator.SOURCE_HASH_MISMATCH
                elif case == "extent":
                    payload["record"]["width_px"] = 18
                    expected = locator.SOURCE_EXTENT_MISMATCH
                elif case == "signature":
                    content = b"NOT-PNG"
                    source.write_bytes(content)
                    payload["record"]["sha256"] = sha256(content).hexdigest()
                    expected = locator.SOURCE_FORMAT_UNSUPPORTED
                elif case == "crc":
                    content = content[:-1] + bytes((content[-1] ^ 1,))
                    source.write_bytes(content)
                    payload["record"]["sha256"] = sha256(content).hexdigest()
                    expected = locator.SOURCE_FILE_UNSAFE
                elif case == "missing_idat":
                    ihdr = struct.pack(">IIBBBBB", 17, 23, 8, 6, 0, 0, 0)
                    content = (
                        b"\x89PNG\r\n\x1a\n"
                        + png_chunk(b"IHDR", ihdr)
                        + png_chunk(b"IEND", b"")
                    )
                    source.write_bytes(content)
                    payload["record"]["sha256"] = sha256(content).hexdigest()
                    expected = locator.SOURCE_FILE_UNSAFE
                else:
                    ihdr = struct.pack(
                        ">IIBBBBB",
                        locator.MAX_SOURCE_DIMENSION_PX + 1,
                        1,
                        8,
                        6,
                        0,
                        0,
                        0,
                    )
                    content = (
                        b"\x89PNG\r\n\x1a\n"
                        + png_chunk(b"IHDR", ihdr)
                        + png_chunk(b"IDAT", b"x")
                        + png_chunk(b"IEND", b"")
                    )
                    source.write_bytes(content)
                    payload["record"]["sha256"] = sha256(content).hexdigest()
                    payload["record"]["width_px"] = (
                        locator.MAX_SOURCE_DIMENSION_PX
                    )
                    payload["record"]["height_px"] = 1
                    expected = locator.SOURCE_FILE_UNSAFE
                write_json(locator_path, payload)
                physical = physical_plan()
                assert_code(
                    self,
                    expected,
                    lambda: locator.validate_shared_artwork_source_locator(
                        locator.select_shared_artwork_source_locator(locator_path),
                        authority=authority.plan_shared_artwork_identity(physical),
                        physical_format_plan=physical,
                        repository_root=repository,
                    ),
                )

    def test_record_rejects_extra_business_fields_and_bad_types(self) -> None:
        forbidden = (
            "size_cm",
            "seller_article",
            "sku",
            "wb_article",
            "barcode",
            "slide_id",
        )
        for field in forbidden:
            with self.subTest(field=field), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                repository, _, locator_path, payload, _ = build_fixture(root)
                payload["record"][field] = "SYNTHETIC"
                write_json(locator_path, payload)
                physical = physical_plan()
                assert_code(
                    self,
                    locator.SOURCE_RECORD_INVALID,
                    lambda: locator.validate_shared_artwork_source_locator(
                        locator.select_shared_artwork_source_locator(locator_path),
                        authority=authority.plan_shared_artwork_identity(physical),
                        physical_format_plan=physical,
                        repository_root=repository,
                    ),
                )

    def test_product_catalog_hostile_or_nonplain_values_fail_fixed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _, _ = build_fixture(root)
            selection = locator.select_shared_artwork_source_locator(locator_path)
            for value in (HostileDict(valid_catalog()), AlwaysEqual(), float("nan")):
                with self.subTest(value_type=type(value).__name__):
                    assert_code(
                        self,
                        locator.PRODUCT_CATALOG_INVALID,
                        lambda item=value: locator.validate_shared_artwork_source_against_product_catalog(
                            selection,
                            product_catalog=item,
                            repository_root=repository,
                        ),
                    )

    def test_plan_and_handle_mutation_deleted_slots_and_cross_artwork_swap_fail(self) -> None:
        plan_fields = {
            "status": AlwaysEqual(),
            "exact_artwork_format_identity_matched": 1,
            "source_content_reviewed": True,
            "source_provenance_approved": True,
            "visual_qa_passed": True,
            "decode_execution_allowed": True,
            "render_execution_allowed": True,
            "release_execution_allowed": True,
            "_identity_commitment_sha256": "0" * 64,
            "_plan_commitment_sha256": "0" * 64,
        }
        for field, replacement in plan_fields.items():
            with self.subTest(plan_field=field), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                _, _, _, _, _, identity, plan = validated_fixture(root)
                object.__setattr__(plan, field, replacement)
                assert_code(
                    self,
                    locator.INTERNAL_INVARIANT_FAILED,
                    lambda: locator.validate_shared_artwork_source_locator_plan(
                        plan,
                        authority=identity,
                        physical_format_plan=physical_plan(),
                    ),
                )

        handle_fields = {
            "source_sha256": AlwaysEqual(),
            "source_extent_px": [17, 23],
            "byte_count": True,
            "_relative_path": "other.png",
            "_identity_commitment_sha256": "0" * 64,
            "_handle_commitment_sha256": "0" * 64,
        }
        for field, replacement in handle_fields.items():
            with self.subTest(handle_field=field), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                _, _, _, _, _, identity, plan = validated_fixture(root)
                object.__setattr__(plan.handle, field, replacement)
                assert_code(
                    self,
                    locator.INTERNAL_INVARIANT_FAILED,
                    lambda: locator.validate_shared_artwork_source_locator_plan(
                        plan,
                        authority=identity,
                        physical_format_plan=physical_plan(),
                    ),
                )

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            first_root = root / "first"
            second_root = root / "second"
            first_root.mkdir()
            second_root.mkdir()
            _, _, _, _, _, first_identity, first_plan = validated_fixture(
                first_root,
                artwork_id="SYNTHETIC-FIRST",
            )
            _, _, _, _, _, _, second_plan = validated_fixture(
                second_root,
                artwork_id="SYNTHETIC-SECOND",
            )
            forged = locator._new_plan(
                second_plan.handle,
                identity_commitment_sha256=first_plan._identity_commitment_sha256,
            )
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.validate_shared_artwork_source_locator_plan(
                    forged,
                    authority=first_identity,
                    physical_format_plan=physical_plan(
                        artwork_id="SYNTHETIC-FIRST"
                    ),
                ),
            )

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, _, _, _, identity, plan = validated_fixture(root)
            fake_repository = root / "forged-repository"
            fake_repository.mkdir()
            forged_handle = locator._new_handle(
                source_role=plan.handle.source_role,
                source_sha256=plan.handle.source_sha256,
                source_extent_px=plan.handle.source_extent_px,
                byte_count=plan.handle.byte_count,
                relative_path=plan.handle._relative_path,
                resolved_path=plan.handle._resolved_path,
                source_root=plan.handle._source_root,
                repository_root=fake_repository,
                identity_commitment_sha256=(
                    plan.handle._identity_commitment_sha256
                ),
            )
            forged_plan = locator._new_plan(
                forged_handle,
                identity_commitment_sha256=plan._identity_commitment_sha256,
            )
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.validate_shared_artwork_source_locator_plan(
                    forged_plan,
                    authority=identity,
                    physical_format_plan=physical_plan(),
                ),
            )

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, _, _, _, identity, plan = validated_fixture(root)
            object.__delattr__(plan, "handle")
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.validate_shared_artwork_source_locator_plan(
                    plan,
                    authority=identity,
                    physical_format_plan=physical_plan(),
                ),
            )

    def test_point_of_use_detects_file_and_marker_toctou_changes(self) -> None:
        for target in ("source", "marker"):
            with self.subTest(target=target), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                _, sources, _, payload, _, identity, plan = validated_fixture(root)
                if target == "source":
                    changed = png_bytes(17, 23, seed=19)
                    (sources / payload["record"]["relative_path"]).write_bytes(changed)
                else:
                    (sources / locator.CONTROLLED_ROOT_MARKER).write_bytes(b"CHANGED\n")
                assert_code(
                    self,
                    locator.POINT_OF_USE_CHANGED,
                    lambda: locator.read_verified_shared_artwork_source_bytes(
                        plan.handle,
                        authority=identity,
                        physical_format_plan=physical_plan(),
                    ),
                )

    def test_point_of_use_rejects_cross_identity_and_hostile_payload_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, _, _, _, identity, plan = validated_fixture(root)
            wrong_physical = physical_plan(artwork_id="SYNTHETIC-WRONG")
            wrong_identity = authority.plan_shared_artwork_identity(wrong_physical)
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.read_verified_shared_artwork_source_bytes(
                    plan.handle,
                    authority=wrong_identity,
                    physical_format_plan=wrong_physical,
                ),
            )
            payload = locator.read_verified_shared_artwork_source_bytes(
                plan.handle,
                authority=identity,
                physical_format_plan=physical_plan(),
            )
            object.__setattr__(payload, "decode_execution_allowed", True)
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.validate_verified_shared_artwork_source_payload(
                    payload,
                    authority=identity,
                    physical_format_plan=physical_plan(),
                ),
            )

    def test_opaque_objects_deny_assignment_copy_pickle_and_asdict(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _, _, identity, plan = validated_fixture(root)
            selection = locator.select_shared_artwork_source_locator(locator_path)
            payload = locator.read_verified_shared_artwork_source_bytes(
                plan.handle,
                authority=identity,
                physical_format_plan=physical_plan(),
            )
            for value in (selection, plan.handle, plan, payload):
                with self.subTest(value_type=type(value).__name__):
                    with self.assertRaises((AttributeError, dataclasses.FrozenInstanceError)):
                        value.status = "OTHER"  # type: ignore[attr-defined]
                    with self.assertRaises(TypeError):
                        copy.copy(value)
                    with self.assertRaises(TypeError):
                        pickle.dumps(value)
                    with self.assertRaises(TypeError):
                        dataclasses.asdict(value)  # type: ignore[arg-type]
                    self.assertIs(copy.deepcopy(value), value)

    def test_summary_rejects_hostile_mutation_without_echoing_value(self) -> None:
        sentinel = "SYNTHETIC-SENSITIVE-VALUE"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, _, _, _, _, plan = validated_fixture(root)
            object.__setattr__(plan, "status", sentinel)
            object.__setattr__(plan.handle, "source_extent_px", sentinel)
            self.assertNotIn(sentinel, repr(plan))
            self.assertNotIn(sentinel, repr(plan.handle))
            with self.assertRaises(locator.SharedArtworkSourceLocatorError) as caught:
                locator.safe_shared_artwork_source_summary(plan)
            self.assertEqual(caught.exception.code, locator.INTERNAL_INVARIANT_FAILED)
            self.assertNotIn(sentinel, str(caught.exception))

    def test_runtime_objects_have_no_physical_size_sku_wb_or_slide_fields(self) -> None:
        forbidden = {
            "size_cm",
            "sizes_cm",
            "selected_size",
            "selected_size_cm",
            "seller_article",
            "sku",
            "wb_article",
            "barcode",
            "group_profile_id",
            "slide_id",
            "output_id",
        }
        for subject in (
            locator.VerifiedSharedArtworkSourceHandle,
            locator.SharedArtworkSourceLocatorPlan,
            locator.VerifiedSharedArtworkSourcePayload,
        ):
            with self.subTest(subject=subject.__name__):
                self.assertTrue(forbidden.isdisjoint(subject.__slots__))

    def test_locator_is_stdlib_metadata_only_no_write_decode_or_generator_import(self) -> None:
        tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
        imported: set[str] = set()
        attributes: set[str] = set()
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imported.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imported.add(node.module.split(".", 1)[0])
            elif isinstance(node, ast.Attribute):
                attributes.add(node.attr)
        forbidden_imports = {
            "PIL",
            "cv2",
            "numpy",
            "requests",
            "socket",
            "subprocess",
            "project_generator",
        }
        self.assertTrue(forbidden_imports.isdisjoint(imported))
        self.assertTrue(
            {
                "write_bytes",
                "write_text",
                "mkdir",
                "unlink",
                "rename",
                "replace",
                "rmdir",
            }.isdisjoint(attributes)
        )
        project_source = PROJECT_GENERATOR_PATH.read_text(encoding="utf-8")
        self.assertNotIn("shared_artwork_source_", project_source)


if __name__ == "__main__":
    unittest.main()
