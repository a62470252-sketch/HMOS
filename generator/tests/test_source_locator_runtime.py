from __future__ import annotations

import ast
import copy
import dataclasses
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from dataclasses import FrozenInstanceError, replace
from unittest.mock import patch
import zlib


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
MODULE_PATH = RUNTIME / "source_locator_runtime.py"
EXAMPLE_PATH = RUNTIME.parent / "config" / "examples" / "source_geometry_locator.example.json"
sys.path.insert(0, str(RUNTIME))

import data_authority  # noqa: E402
import source_geometry_authority  # noqa: E402
import source_locator_runtime as locator  # noqa: E402


DEFAULT_SIZES = (
    (10, 20),
    (20, 30),
    (30, 40),
    (35, 44),
    (40, 50),
    (50, 60),
)
SAME_RATIO_SIZES = (
    (10, 20),
    (20, 40),
    (30, 60),
    (40, 80),
    (50, 100),
    (60, 120),
)


class AlwaysEqual:
    def __eq__(self, other: object) -> bool:
        return True


def physical_plan(
    *,
    artwork_id: str = "SYNTHETIC-ARTWORK",
    sizes: tuple[tuple[int, int], ...] = DEFAULT_SIZES,
) -> data_authority.PhysicalFormatPlan:
    return data_authority.PhysicalFormatPlan(
        version=str(data_authority.EXPECTED_BINDING_CONTRACT["version"]),
        status=str(data_authority.EXPECTED_BINDING_CONTRACT["status"]),
        matrix_sha256=str(
            data_authority.EXPECTED_BINDING_CONTRACT["matrix_sha256"]
        ),
        artwork_id=artwork_id,
        group_profile_id="SYNTHETIC-PROFILE",
        format_code="VERTICAL",
        scene_key="vertical",
        orientation="Portrait",
        sizes_cm=sizes,
        selected_size_cm=sizes[0],
        release_execution_allowed=False,
    )


def png_chunk(name: bytes, content: bytes) -> bytes:
    crc = zlib.crc32(name)
    crc = zlib.crc32(content, crc) & 0xFFFFFFFF
    return struct.pack(">I", len(content)) + name + content + struct.pack(">I", crc)


def png_bytes(width: int, height: int, seed: int) -> bytes:
    pixel = bytes((seed % 251, (seed * 3) % 251, (seed * 7) % 251, 255))
    rows = b"".join(b"\x00" + pixel * width for _ in range(height))
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + png_chunk(b"IDAT", zlib.compress(rows))
        + png_chunk(b"IEND", b"")
    )


def write_json(path: Path, value: object) -> None:
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )


def build_fixture(
    root: Path,
    *,
    artwork_id: str = "SYNTHETIC-ARTWORK",
    sizes: tuple[tuple[int, int], ...] = DEFAULT_SIZES,
) -> tuple[Path, Path, Path, dict[str, object]]:
    repository = root / "repository"
    sources = root / "controlled-sources"
    locator_dir = root / "local-config"
    repository.mkdir()
    sources.mkdir()
    locator_dir.mkdir()
    (sources / locator.CONTROLLED_ROOT_MARKER).write_bytes(
        locator.CONTROLLED_ROOT_MARKER_TEXT.encode("utf-8")
    )
    records: list[dict[str, object]] = []
    for index, (width_cm, height_cm) in enumerate(sizes):
        width_px = width_cm * 2
        height_px = height_cm * 2
        relative = f"source-{index:02d}.png"
        content = png_bytes(width_px, height_px, index + 1)
        (sources / relative).write_bytes(content)
        records.append(
            {
                "size_cm": [width_cm, height_cm],
                "relative_path": relative,
                "sha256": hashlib.sha256(content).hexdigest(),
                "width_px": width_px,
                "height_px": height_px,
                "role": source_geometry_authority.SOURCE_EVIDENCE_ROLE,
            }
        )
    payload: dict[str, object] = {
        "version": locator.SOURCE_LOCATOR_VERSION,
        "artwork_id": artwork_id,
        "source_root": str(sources.resolve()),
        "records": records,
    }
    locator_path = locator_dir / locator.LOCAL_LOCATOR_FILENAME
    write_json(locator_path, payload)
    return repository, sources, locator_path, payload


def assert_code(
    test_case: unittest.TestCase,
    code: str,
    callback: object,
) -> None:
    with test_case.assertRaises(locator.SourceLocatorError) as caught:
        callback()  # type: ignore[operator]
    test_case.assertEqual(caught.exception.code, code)
    test_case.assertEqual(str(caught.exception), code)


class SourceLocatorRuntimeTests(unittest.TestCase):
    def test_tracked_example_is_placeholder_only_and_never_a_local_locator(self) -> None:
        payload = json.loads(EXAMPLE_PATH.read_text(encoding="utf-8"))
        self.assertEqual(
            set(payload),
            {"version", "artwork_id", "source_root", "records"},
        )
        self.assertEqual(len(payload["records"]), 6)
        self.assertNotEqual(EXAMPLE_PATH.name, locator.LOCAL_LOCATOR_FILENAME)
        self.assertTrue(str(payload["artwork_id"]).startswith("<"))
        self.assertTrue(str(payload["source_root"]).startswith("<"))
        for record in payload["records"]:
            self.assertEqual(record["sha256"], "<64_HEX_SHA256>")
            self.assertEqual(
                record["role"],
                source_geometry_authority.SOURCE_EVIDENCE_ROLE,
            )

    def test_selection_is_explicit_named_and_path_private(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(root)
            selected = locator.select_source_locator_path(locator_path)
            self.assertEqual(selected.source, "cli")
            self.assertNotIn(str(locator_path), repr(selected))
            with self.assertRaises(TypeError):
                locator.SourceLocatorSelection()  # type: ignore[call-arg]
            with self.assertRaises(TypeError):
                dataclasses.asdict(selected)  # type: ignore[arg-type]

            with patch.dict(
                os.environ,
                {locator.LOCATOR_ENV: str(locator_path)},
                clear=False,
            ):
                from_env = locator.select_source_locator_path(None)
            self.assertEqual(from_env.source, "environment")
            self.assertEqual(from_env.path, selected.path)

            with patch.dict(os.environ, {locator.LOCATOR_ENV: ""}, clear=False):
                assert_code(
                    self,
                    locator.LOCATOR_SELECTION_REQUIRED,
                    lambda: locator.select_source_locator_path(None),
                )
            wrong_name = locator_path.with_name("other.local.json")
            wrong_name.write_bytes(locator_path.read_bytes())
            assert_code(
                self,
                locator.LOCATOR_FILENAME_INVALID,
                lambda: locator.select_source_locator_path(wrong_name),
            )
            relative = Path(locator.LOCAL_LOCATOR_FILENAME)
            assert_code(
                self,
                locator.LOCATOR_FILENAME_INVALID,
                lambda: locator.select_source_locator_path(relative),
            )

    def test_valid_six_source_plan_is_path_private_and_no_render(self) -> None:
        sentinel_artwork = "SYNTHETIC-PRIVATE-ARTWORK"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, _ = build_fixture(
                root,
                artwork_id=sentinel_artwork,
            )
            plan = locator.validate_per_size_source_locator(
                locator.select_source_locator_path(locator_path),
                physical_format_plan=physical_plan(artwork_id=sentinel_artwork),
                repository_root=repository,
            )
            self.assertEqual(plan.status, locator.SOURCE_LOCATOR_STATUS)
            self.assertEqual(plan.sizes_cm, DEFAULT_SIZES)
            self.assertEqual(len(plan.handles), 6)
            self.assertTrue(plan.exact_artwork_identity_matched)
            self.assertTrue(plan.dedicated_source_root_validated)
            self.assertTrue(plan.source_locator_validated)
            self.assertFalse(plan.source_content_reviewed)
            self.assertFalse(plan.source_provenance_approved)
            self.assertTrue(plan.visual_qa_required)
            self.assertFalse(plan.visual_qa_passed)
            self.assertFalse(plan.render_execution_allowed)
            self.assertFalse(plan.release_execution_allowed)
            self.assertFalse(plan.source_geometry_plan.source_locator_validated)
            rendered = repr(plan)
            self.assertNotIn(str(sources), rendered)
            self.assertNotIn(sentinel_artwork, rendered)
            self.assertNotIn(plan.handles[0].source_sha256, rendered)
            with self.assertRaises(TypeError):
                dataclasses.asdict(plan)  # type: ignore[arg-type]
            summary = locator.safe_source_locator_summary(plan)
            self.assertEqual(summary["source_count"], 6)
            self.assertNotIn("path", json.dumps(summary))
            self.assertNotIn(sentinel_artwork, json.dumps(summary))
            with self.assertRaises(FrozenInstanceError):
                plan.render_execution_allowed = True  # type: ignore[misc]
            with self.assertRaises(TypeError):
                locator.VerifiedSourceHandle()  # type: ignore[call-arg]

    def test_point_of_use_returns_hidden_verified_bytes_then_detects_change(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _ = build_fixture(root)
            plan = locator.validate_per_size_source_locator(
                locator.select_source_locator_path(locator_path),
                physical_format_plan=physical_plan(),
                repository_root=repository,
            )
            handle = plan.handles[0]
            payload = locator.read_verified_source_bytes(handle)
            self.assertTrue(payload.point_of_use_bytes_verified)
            self.assertEqual(hashlib.sha256(payload.content).hexdigest(), handle.source_sha256)
            self.assertNotIn(repr(payload.content), repr(payload))
            self.assertFalse(payload.source_content_reviewed)
            self.assertFalse(payload.render_execution_allowed)
            self.assertFalse(payload.release_execution_allowed)
            with self.assertRaises(TypeError):
                dataclasses.asdict(payload)  # type: ignore[arg-type]

            handle._path.write_bytes(
                png_bytes(
                    handle.source_extent_px[0],
                    handle.source_extent_px[1],
                    99,
                )
            )
            assert_code(
                self,
                locator.POINT_OF_USE_CHANGED,
                lambda: locator.read_verified_source_bytes(handle),
            )

    def test_handle_private_identity_commitment_detects_rebinding(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _ = build_fixture(root)
            physical = physical_plan()
            plan = locator.validate_per_size_source_locator(
                locator.select_source_locator_path(locator_path),
                physical_format_plan=physical,
                repository_root=repository,
            )
            handle = plan.handles[0]
            commitment = handle._identity_commitment_sha256
            object.__setattr__(handle, "_source_root", handle._repository_root)
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.validate_source_locator_plan(
                    plan,
                    physical_format_plan=physical,
                ),
            )
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.read_verified_source_bytes(handle),
            )
            self.assertNotIn(commitment, repr(handle))

    def test_hostile_plan_size_values_fail_with_fixed_internal_code(self) -> None:
        class Boom:
            def __eq__(self, _other: object) -> bool:
                raise RuntimeError("must not escape")

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _ = build_fixture(root)
            physical = physical_plan()
            plan = locator.validate_per_size_source_locator(
                locator.select_source_locator_path(locator_path),
                physical_format_plan=physical,
                repository_root=repository,
            )
            object.__setattr__(plan, "sizes_cm", (Boom(),) * 6)
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.validate_source_locator_plan(
                    plan,
                    physical_format_plan=physical,
                ),
            )

    def test_deleted_plan_slots_fail_with_fixed_internal_code(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _ = build_fixture(root)
            physical = physical_plan()
            plan = locator.validate_per_size_source_locator(
                locator.select_source_locator_path(locator_path),
                physical_format_plan=physical,
                repository_root=repository,
            )
            object.__delattr__(plan, "version")
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.validate_source_locator_plan(
                    plan,
                    physical_format_plan=physical,
                ),
            )

    def test_deleted_physical_plan_slot_fails_with_fixed_code(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _ = build_fixture(root)
            physical = physical_plan()
            plan = locator.validate_per_size_source_locator(
                locator.select_source_locator_path(locator_path),
                physical_format_plan=physical,
                repository_root=repository,
            )
            object.__delattr__(physical, "version")
            assert_code(
                self,
                locator.PHYSICAL_PLAN_INVALID,
                lambda: locator.validate_source_locator_plan(
                    plan,
                    physical_format_plan=physical,
                ),
            )

    def test_plan_cannot_be_revalidated_for_a_different_artwork(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _ = build_fixture(root)
            original = physical_plan(artwork_id="SYNTHETIC-ARTWORK")
            plan = locator.validate_per_size_source_locator(
                locator.select_source_locator_path(locator_path),
                physical_format_plan=original,
                repository_root=repository,
            )
            foreign = physical_plan(artwork_id="SYNTHETIC-FOREIGN-ARTWORK")
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.validate_source_locator_plan(
                    plan,
                    physical_format_plan=foreign,
                ),
            )
            rendered = repr(plan)
            self.assertNotIn(original.artwork_id, rendered)
            self.assertNotIn(plan._artwork_identity_sha256, rendered)
            surrogate = physical_plan(artwork_id="\ud800")
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.validate_source_locator_plan(
                    plan,
                    physical_format_plan=surrogate,
                ),
            )

            class Boom:
                def __ne__(self, _other: object) -> bool:
                    raise RuntimeError("must not escape")

            object.__setattr__(plan, "_artwork_identity_sha256", Boom())
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.validate_source_locator_plan(
                    plan,
                    physical_format_plan=original,
                ),
            )

    def test_record_order_is_not_authority(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, payload = build_fixture(root)
            selected = locator.select_source_locator_path(locator_path)
            first = locator.validate_per_size_source_locator(
                selected,
                physical_format_plan=physical_plan(),
                repository_root=repository,
            )
            reversed_payload = copy.deepcopy(payload)
            reversed_payload["records"] = list(
                reversed(reversed_payload["records"])  # type: ignore[arg-type]
            )
            write_json(locator_path, reversed_payload)
            second = locator.validate_per_size_source_locator(
                locator.select_source_locator_path(locator_path),
                physical_format_plan=copy.deepcopy(physical_plan()),
                repository_root=repository,
            )
            self.assertEqual(first, second)

    def test_artwork_identity_is_exact_and_checked_before_source_root_io(self) -> None:
        exact = "SYNTHETIC-x-х-×-ARTWORK "
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, payload = build_fixture(
                root,
                artwork_id=exact,
            )
            valid = locator.validate_per_size_source_locator(
                locator.select_source_locator_path(locator_path),
                physical_format_plan=physical_plan(artwork_id=exact),
                repository_root=repository,
            )
            self.assertTrue(valid.exact_artwork_identity_matched)

            (sources / locator.CONTROLLED_ROOT_MARKER).unlink()
            for mismatch in (exact.strip(), exact.replace("х", "x"), 1, True):
                changed = copy.deepcopy(payload)
                changed["artwork_id"] = mismatch
                write_json(locator_path, changed)
                assert_code(
                    self,
                    locator.ARTWORK_ID_MISMATCH,
                    lambda: locator.validate_per_size_source_locator(
                        locator.select_source_locator_path(locator_path),
                        physical_format_plan=physical_plan(artwork_id=exact),
                        repository_root=repository,
                    ),
                )

    def test_record_set_is_exact_before_source_file_io(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, payload = build_fixture(root)
            (sources / locator.CONTROLLED_ROOT_MARKER).unlink()
            records = payload["records"]  # type: ignore[assignment]
            defects = (
                records[:-1],
                records + [copy.deepcopy(records[-1])],
                records[:-1]
                + [
                    {
                        **copy.deepcopy(records[-1]),
                        "size_cm": list(records[0]["size_cm"]),
                    }
                ],
            )
            for defect in defects:
                changed = copy.deepcopy(payload)
                changed["records"] = defect
                write_json(locator_path, changed)
                assert_code(
                    self,
                    locator.RECORD_SET_INVALID,
                    lambda: locator.validate_per_size_source_locator(
                        locator.select_source_locator_path(locator_path),
                        physical_format_plan=physical_plan(),
                        repository_root=repository,
                    ),
                )

    def test_locator_json_and_schema_fail_with_fixed_codes(self) -> None:
        sentinel = "SYNTHETIC-SENSITIVE-LOCATOR-VALUE"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, payload = build_fixture(root)
            cases = (
                (
                    ('{"version":"1.0","version":"' + sentinel + '"}').encode(),
                    locator.LOCATOR_JSON_INVALID,
                ),
                (b"\xff\xfe" + sentinel.encode(), locator.LOCATOR_JSON_INVALID),
                (json.dumps({**payload, "extra": sentinel}).encode(), locator.LOCATOR_SCHEMA_INVALID),
                (json.dumps({**payload, "version": "2.0"}).encode(), locator.LOCATOR_SCHEMA_INVALID),
            )
            for content, expected in cases:
                locator_path.write_bytes(content)
                with self.subTest(code=expected):
                    with self.assertRaises(locator.SourceLocatorError) as caught:
                        locator.validate_per_size_source_locator(
                            locator.select_source_locator_path(locator_path),
                            physical_format_plan=physical_plan(),
                            repository_root=repository,
                        )
                    self.assertEqual(caught.exception.code, expected)
                    self.assertNotIn(sentinel, str(caught.exception))
                    self.assertNotIn(str(locator_path), str(caught.exception))

    def test_dedicated_root_marker_and_repository_separation_are_mandatory(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, payload = build_fixture(root)
            marker = sources / locator.CONTROLLED_ROOT_MARKER
            marker.write_text("WRONG", encoding="utf-8")
            assert_code(
                self,
                locator.SOURCE_ROOT_UNSAFE,
                lambda: locator.validate_per_size_source_locator(
                    locator.select_source_locator_path(locator_path),
                    physical_format_plan=physical_plan(),
                    repository_root=repository,
                ),
            )

            marker.write_bytes(locator.CONTROLLED_ROOT_MARKER_TEXT.encode("utf-8"))
            ancestor = copy.deepcopy(payload)
            ancestor["source_root"] = str(root.resolve())
            for record in ancestor["records"]:
                record["relative_path"] = str(
                    Path("controlled-sources") / record["relative_path"]
                )
            (root / locator.CONTROLLED_ROOT_MARKER).write_bytes(
                locator.CONTROLLED_ROOT_MARKER_TEXT.encode("utf-8")
            )
            write_json(locator_path, ancestor)
            assert_code(
                self,
                locator.SOURCE_ROOT_UNSAFE,
                lambda: locator.validate_per_size_source_locator(
                    locator.select_source_locator_path(locator_path),
                    physical_format_plan=physical_plan(),
                    repository_root=repository,
                ),
            )

            inside = repository / "sources"
            sources.rename(inside)
            moved = copy.deepcopy(payload)
            moved["source_root"] = str(inside.resolve())
            write_json(locator_path, moved)
            assert_code(
                self,
                locator.SOURCE_ROOT_UNSAFE,
                lambda: locator.validate_per_size_source_locator(
                    locator.select_source_locator_path(locator_path),
                    physical_format_plan=physical_plan(),
                    repository_root=repository,
                ),
            )

    def test_source_paths_are_relative_contained_unique_png_files(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, payload = build_fixture(root)
            outside = root / "outside.png"
            outside.write_bytes(png_bytes(20, 40, 1))
            records = payload["records"]  # type: ignore[assignment]
            defects = (
                ("../outside.png", locator.SOURCE_PATH_INVALID),
                (str(outside.resolve()), locator.SOURCE_PATH_INVALID),
                ("missing.png", locator.SOURCE_FILE_UNAVAILABLE),
                ("source-00.jpg", locator.SOURCE_FORMAT_UNSUPPORTED),
                (records[0]["relative_path"], locator.SOURCE_PATH_INVALID),
            )
            (sources / "source-00.jpg").write_bytes(
                (sources / records[0]["relative_path"]).read_bytes()
            )
            for replacement, expected in defects:
                changed = copy.deepcopy(payload)
                changed_records = changed["records"]
                changed_records[1]["relative_path"] = replacement
                write_json(locator_path, changed)
                with self.subTest(code=expected):
                    assert_code(
                        self,
                        expected,
                        lambda: locator.validate_per_size_source_locator(
                            locator.select_source_locator_path(locator_path),
                            physical_format_plan=physical_plan(),
                            repository_root=repository,
                        ),
                    )

            changed = copy.deepcopy(payload)
            changed["records"][1]["relative_path"] = "source-00.jpg"
            changed["records"][1]["sha256"] = hashlib.sha256(
                (sources / "source-00.jpg").read_bytes()
            ).hexdigest()
            write_json(locator_path, changed)
            assert_code(
                self,
                locator.SOURCE_FORMAT_UNSUPPORTED,
                lambda: locator.validate_per_size_source_locator(
                    locator.select_source_locator_path(locator_path),
                    physical_format_plan=physical_plan(),
                    repository_root=repository,
                ),
            )

    def test_hash_dimensions_role_and_png_container_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, payload = build_fixture(root)
            mutations = (
                ("sha256", "f" * 64, locator.SOURCE_HASH_MISMATCH),
                ("sha256", "F" * 64, locator.RECORD_SET_INVALID),
                ("width_px", 999, locator.SOURCE_DIMENSIONS_MISMATCH),
                ("role", "OTHER", locator.RECORD_SET_INVALID),
            )
            for key, value, expected in mutations:
                changed = copy.deepcopy(payload)
                changed["records"][0][key] = value
                write_json(locator_path, changed)
                with self.subTest(key=key):
                    assert_code(
                        self,
                        expected,
                        lambda: locator.validate_per_size_source_locator(
                            locator.select_source_locator_path(locator_path),
                            physical_format_plan=physical_plan(),
                            repository_root=repository,
                        ),
                    )

            target = sources / payload["records"][0]["relative_path"]
            corrupt = bytearray(target.read_bytes())
            corrupt[-5] ^= 1
            target.write_bytes(corrupt)
            changed = copy.deepcopy(payload)
            changed["records"][0]["sha256"] = hashlib.sha256(corrupt).hexdigest()
            write_json(locator_path, changed)
            assert_code(
                self,
                locator.SOURCE_FILE_UNSAFE,
                lambda: locator.validate_per_size_source_locator(
                    locator.select_source_locator_path(locator_path),
                    physical_format_plan=physical_plan(),
                    repository_root=repository,
                ),
            )

    def test_distinct_names_cannot_hide_one_hardlinked_physical_file(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, payload = build_fixture(
                root,
                sizes=SAME_RATIO_SIZES,
            )
            first = payload["records"][0]
            second = payload["records"][1]
            first_path = sources / first["relative_path"]
            second_path = sources / second["relative_path"]
            second_path.unlink()
            os.link(first_path, second_path)
            second["sha256"] = first["sha256"]
            second["width_px"] = first["width_px"]
            second["height_px"] = first["height_px"]
            write_json(locator_path, payload)
            assert_code(
                self,
                locator.SOURCE_PATH_INVALID,
                lambda: locator.validate_per_size_source_locator(
                    locator.select_source_locator_path(locator_path),
                    physical_format_plan=physical_plan(sizes=SAME_RATIO_SIZES),
                    repository_root=repository,
                ),
            )

    def test_geometry_ratio_incompatibility_remains_blocked(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, payload = build_fixture(root)
            record = payload["records"][3]
            content = png_bytes(70, 89, 22)
            target = sources / record["relative_path"]
            target.write_bytes(content)
            record["sha256"] = hashlib.sha256(content).hexdigest()
            record["width_px"] = 70
            record["height_px"] = 89
            write_json(locator_path, payload)
            assert_code(
                self,
                locator.SOURCE_GEOMETRY_INCOMPATIBLE,
                lambda: locator.validate_per_size_source_locator(
                    locator.select_source_locator_path(locator_path),
                    physical_format_plan=physical_plan(),
                    repository_root=repository,
                ),
            )

    def test_forged_physical_and_transport_objects_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _ = build_fixture(root)
            selection = locator.select_source_locator_path(locator_path)
            for defect in (
                object(),
                replace(physical_plan(), scene_key=AlwaysEqual()),
                replace(physical_plan(), release_execution_allowed=True),
            ):
                assert_code(
                    self,
                    locator.PHYSICAL_PLAN_INVALID,
                    lambda defect=defect: locator.validate_per_size_source_locator(
                        selection,
                        physical_format_plan=defect,  # type: ignore[arg-type]
                        repository_root=repository,
                    ),
                )
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.validate_source_locator_plan(
                    object(),
                    physical_format_plan=physical_plan(),
                ),
            )
            assert_code(
                self,
                locator.INTERNAL_INVARIANT_FAILED,
                lambda: locator.read_verified_source_bytes(object()),  # type: ignore[arg-type]
            )

    def test_module_is_stdlib_io_only_with_no_renderer_network_or_write_surface(self) -> None:
        source = MODULE_PATH.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(MODULE_PATH))
        imports = set()
        calls = []
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                imports.update(alias.name.split(".", 1)[0] for alias in node.names)
            elif isinstance(node, ast.ImportFrom) and node.module:
                imports.add(node.module.split(".", 1)[0])
            elif isinstance(node, ast.Call):
                calls.append(ast.unparse(node.func))
        self.assertTrue(
            imports.isdisjoint(
                {
                    "cv2",
                    "numpy",
                    "PIL",
                    "requests",
                    "socket",
                    "subprocess",
                    "urllib",
                    "hero",
                    "project_generator",
                }
            )
        )
        self.assertFalse(any(name in {"print", "open"} for name in calls))
        for forbidden in (
            ".write_bytes(",
            ".write_text(",
            ".mkdir(",
            ".unlink(",
            ".rename(",
            "render_execution_allowed=True",
            "release_execution_allowed=True",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)
        for code in (
            locator.LOCATOR_SELECTION_REQUIRED,
            locator.LOCATOR_FILENAME_INVALID,
            locator.LOCATOR_UNAVAILABLE,
            locator.LOCATOR_JSON_INVALID,
            locator.LOCATOR_SCHEMA_INVALID,
            locator.PHYSICAL_PLAN_INVALID,
            locator.ARTWORK_ID_MISMATCH,
            locator.SOURCE_ROOT_INVALID,
            locator.SOURCE_ROOT_UNSAFE,
            locator.RECORD_SET_INVALID,
            locator.SOURCE_PATH_INVALID,
            locator.SOURCE_FILE_UNAVAILABLE,
            locator.SOURCE_FILE_UNSAFE,
            locator.SOURCE_HASH_MISMATCH,
            locator.SOURCE_DIMENSIONS_MISMATCH,
            locator.SOURCE_FORMAT_UNSUPPORTED,
            locator.SOURCE_GEOMETRY_INCOMPATIBLE,
            locator.POINT_OF_USE_CHANGED,
            locator.INTERNAL_INVARIANT_FAILED,
        ):
            self.assertRegex(code, r"^SL\d{3}_[A-Z_]+$")


if __name__ == "__main__":
    unittest.main()
