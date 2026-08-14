from __future__ import annotations

import ast
import copy
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from dataclasses import FrozenInstanceError
from functools import lru_cache
import hashlib
import inspect
from io import StringIO
import json
import os
from pathlib import Path
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib


CANDIDATE_GENERATOR = Path(__file__).resolve().parents[1]
CANDIDATE_ROOT = CANDIDATE_GENERATOR.parent
CANDIDATE_RUNTIME = CANDIDATE_GENERATOR / "runtime"
CANDIDATE_PIPELINE = CANDIDATE_ROOT / "pipeline"
MODULE_PATH = CANDIDATE_RUNTIME / "single_sku_source_preflight.py"
SELECTOR_PATH = CANDIDATE_PIPELINE / "single_sku_pilot_binding_selector_v1.py"
SCHEMA_PATH = (
    CANDIDATE_GENERATOR
    / "config"
    / "single_sku_source_geometry_locator.schema.json"
)
EXAMPLE_PATH = (
    CANDIDATE_GENERATOR
    / "config"
    / "examples"
    / "single_sku_source_geometry_locator.example.json"
)
DOC_PATH = (
    CANDIDATE_GENERATOR
    / "config"
    / "SINGLE_SKU_SOURCE_GEOMETRY_LOCATOR.md"
)
GITIGNORE_PATH = CANDIDATE_ROOT / ".gitignore"
RUNTIME_AGENTS_PATH = CANDIDATE_RUNTIME / "AGENTS.md"
CONFIG_README_PATH = CANDIDATE_GENERATOR / "config" / "README.md"
GENERATOR_README_PATH = CANDIDATE_GENERATOR / "README.md"


def _canonical_root() -> Path:
    configured = os.environ.get("HMOS_CANONICAL_TEST_ROOT")
    if configured:
        selected = Path(configured).resolve()
        if (selected / "generator" / "runtime" / "data_authority.py").is_file():
            return selected
        raise RuntimeError("configured canonical runtime unavailable")
    for candidate in (CANDIDATE_ROOT, *CANDIDATE_ROOT.parents):
        if (candidate / "generator" / "runtime" / "data_authority.py").is_file():
            return candidate
    sibling = CANDIDATE_ROOT.parents[2] / "HMOS_STABILIZATION"
    if (sibling / "generator" / "runtime" / "data_authority.py").is_file():
        return sibling
    raise RuntimeError("canonical runtime unavailable")


CANONICAL_ROOT = _canonical_root()
CANONICAL_RUNTIME = CANONICAL_ROOT / "generator" / "runtime"
CANONICAL_PIPELINE = CANONICAL_ROOT / "pipeline"
for path in (
    CANONICAL_RUNTIME,
    CANONICAL_PIPELINE,
    CANDIDATE_PIPELINE,
    CANDIDATE_RUNTIME,
):
    sys.path.insert(0, str(path))

import data_authority  # noqa: E402
import single_sku_pilot_binding_selector_v1 as binding_selector  # noqa: E402
import single_sku_source_preflight as preflight  # noqa: E402
import source_geometry_authority  # noqa: E402
import source_locator_runtime  # noqa: E402


PILOT_ARTWORK_ID = binding_selector.PILOT_ARTWORK_ID
OTHER_ACCEPTED_ARTWORK_ID = "1043"
ACCEPTED_SIZES = binding_selector.ACCEPTED_VERTICAL_SIZES_CM


def png_chunk(name: bytes, content: bytes) -> bytes:
    crc = zlib.crc32(name)
    crc = zlib.crc32(content, crc) & 0xFFFFFFFF
    return struct.pack(">I", len(content)) + name + content + struct.pack(">I", crc)


@lru_cache(maxsize=16)
def png_bytes(width: int, height: int, seed: int = 17) -> bytes:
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
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def tree_fingerprint(root: Path) -> dict[str, tuple[int, int, str]]:
    return {
        str(path.relative_to(root)): (
            path.stat().st_size,
            path.stat().st_mtime_ns,
            hashlib.sha256(path.read_bytes()).hexdigest(),
        )
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


def synthetic_binding(
    *,
    artwork_id: str = PILOT_ARTWORK_ID,
    selected_index: int = 0,
    wb_assigned: bool = False,
) -> dict[str, object]:
    variants: list[dict[str, object]] = []
    for index, (width_cm, height_cm) in enumerate(ACCEPTED_SIZES, start=1):
        selected = index - 1 == selected_index
        variants.append(
            {
                "size": f"{width_cm}\u00d7{height_cm}",
                "source_size": f"{width_cm}\u0445{height_cm}",
                "width_cm": width_cm,
                "height_cm": height_cm,
                "format": "VERTICAL",
                "seller_article": f" SYNTHETIC-SELLER-{index} ",
                "wb_article": "SYNTHETIC-WB" if selected and wb_assigned else None,
                "barcode": "SYNTHETIC-BARCODE" if selected and wb_assigned else None,
                "verified": True,
                "wb_verified": bool(selected and wb_assigned),
                "source": data_authority.BOUND_VARIANT_SOURCE,
                "lifecycle": "published" if selected and wb_assigned else "future",
                "release_allowed": False,
                "release_blocker": "SYNTHETIC-BLOCKER",
                "source_records": [],
            }
        )
    return {
        "artwork_id": int(artwork_id),
        "profile_id": "SYNTHETIC-PROFILE",
        "format": "VERTICAL",
        "orientation": "Portrait",
        "variants": variants,
    }


def synthetic_physical_plan(
    *,
    artwork_id: str = PILOT_ARTWORK_ID,
    selected_index: int = 0,
) -> data_authority.PhysicalFormatPlan:
    return data_authority.PhysicalFormatPlan(
        version=str(data_authority.EXPECTED_BINDING_CONTRACT["version"]),
        status=str(data_authority.EXPECTED_BINDING_CONTRACT["status"]),
        matrix_sha256=str(data_authority.EXPECTED_BINDING_CONTRACT["matrix_sha256"]),
        artwork_id=artwork_id,
        group_profile_id="SYNTHETIC-PROFILE",
        format_code="VERTICAL",
        scene_key="vertical",
        orientation="Portrait",
        sizes_cm=ACCEPTED_SIZES,
        selected_size_cm=ACCEPTED_SIZES[selected_index],
        release_execution_allowed=False,
    )


@contextmanager
def patched_operational_matrix(
    *,
    artwork_id: str = PILOT_ARTWORK_ID,
    selected_index: int = 0,
    wb_assigned: bool = False,
):
    binding = synthetic_binding(
        artwork_id=artwork_id,
        selected_index=selected_index,
        wb_assigned=wb_assigned,
    )
    with patch.object(
        binding_selector.binding_applier,
        "_load_accepted_matrix",
        return_value={"synthetic": True},
    ) as load_matrix, patch.object(
        binding_selector.binding_applier,
        "_matrix_authoritative_records",
        return_value=([], {}),
    ) as matrix_records, patch.object(
        binding_selector.binding_applier,
        "_build_bindings",
        return_value={int(artwork_id): binding},
    ) as build_bindings:
        yield load_matrix, matrix_records, build_bindings


@contextmanager
def patched_preflight_binding(
    *,
    artwork_id: str = PILOT_ARTWORK_ID,
    selected_index: int = 0,
    wb_assigned: bool = False,
):
    selection = binding_selector._new_selection(
        physical_format_plan=synthetic_physical_plan(
            artwork_id=artwork_id,
            selected_index=selected_index,
        ),
        wb_assigned_count=int(wb_assigned),
    )
    selection = binding_selector.validate_single_sku_pilot_binding_selection(selection)
    with patch.object(
        binding_selector,
        "select_single_sku_pilot_binding",
        return_value=selection,
    ) as selected:
        yield selected


def build_fixture(
    root: Path,
    *,
    artwork_id: str = PILOT_ARTWORK_ID,
    size_index: int = 0,
) -> tuple[Path, Path, Path, dict[str, object]]:
    repository = root / "repository"
    sources = root / "controlled-sources"
    local_config = root / "local-config"
    repository.mkdir()
    sources.mkdir()
    local_config.mkdir()
    (sources / source_locator_runtime.CONTROLLED_ROOT_MARKER).write_bytes(
        source_locator_runtime.CONTROLLED_ROOT_MARKER_TEXT.encode("utf-8")
    )

    width_cm, height_cm = ACCEPTED_SIZES[size_index]
    width_px, height_px = preflight.PILOT_SOURCE_EXTENT_PX
    content = png_bytes(width_px, height_px)
    source_name = "synthetic-pilot.png"
    (sources / source_name).write_bytes(content)
    payload: dict[str, object] = {
        "version": preflight.LOCATOR_VERSION,
        "artwork_id": artwork_id,
        "source_root": str(sources.resolve()),
        "record": {
            "size_cm": [width_cm, height_cm],
            "relative_path": source_name,
            "sha256": hashlib.sha256(content).hexdigest(),
            "width_px": width_px,
            "height_px": height_px,
            "role": source_geometry_authority.SOURCE_EVIDENCE_ROLE,
        },
    }
    locator_path = local_config / preflight.LOCAL_LOCATOR_FILENAME
    write_json(locator_path, payload)
    return repository, sources, locator_path, payload


def assert_code(
    test_case: unittest.TestCase,
    expected: str,
    callback: object,
) -> None:
    with test_case.assertRaises(preflight.SingleSkuSourcePreflightError) as caught:
        callback()  # type: ignore[operator]
    test_case.assertEqual(caught.exception.code, expected)
    test_case.assertEqual(str(caught.exception), expected)


class SingleSkuBindingSelectorTests(unittest.TestCase):
    def test_real_pinned_matrix_selects_authorized_pilot_no_write(self) -> None:
        selection = binding_selector.select_single_sku_pilot_binding(
            artwork_id=PILOT_ARTWORK_ID,
            size_cm=binding_selector.PILOT_SIZE_CM,
        )
        physical = binding_selector.selected_physical_format_plan(selection)
        summary = binding_selector.safe_single_sku_binding_summary(selection)
        self.assertEqual(physical.artwork_id, PILOT_ARTWORK_ID)
        self.assertEqual(physical.selected_size_cm, binding_selector.PILOT_SIZE_CM)
        self.assertEqual(summary["wb_assigned_count"], 0)
        self.assertEqual(summary["wb_unassigned_count"], 1)
        self.assertEqual(summary["blocked_size_count"], 5)
        self.assertEqual(summary["render_execution_allowed_count"], 0)
        self.assertEqual(summary["release_execution_allowed_count"], 0)
        self.assertNotIn(PILOT_ARTWORK_ID, repr(selection))

    def test_public_selector_wraps_exact_pinned_matrix_chain_in_memory(self) -> None:
        selected_index = 0
        with patched_operational_matrix(
            selected_index=selected_index,
            wb_assigned=False,
        ) as calls:
            selection = binding_selector.select_single_sku_pilot_binding(
                artwork_id=PILOT_ARTWORK_ID,
                size_cm=binding_selector.PILOT_SIZE_CM,
            )
        for call in calls:
            call.assert_called_once()
        physical = binding_selector.selected_physical_format_plan(selection)
        summary = binding_selector.safe_single_sku_binding_summary(selection)
        self.assertEqual(physical.artwork_id, PILOT_ARTWORK_ID)
        self.assertEqual(physical.selected_size_cm, binding_selector.PILOT_SIZE_CM)
        self.assertEqual(summary["bound_product_count"], 1)
        self.assertEqual(summary["bound_size_count"], 6)
        self.assertEqual(summary["selected_size_count"], 1)
        self.assertEqual(summary["blocked_size_count"], 5)
        self.assertEqual(summary["wb_assigned_count"], 0)
        self.assertEqual(summary["wb_unassigned_count"], 1)
        self.assertNotIn(PILOT_ARTWORK_ID, repr(selection))
        self.assertNotIn("28", repr(selection))
        self.assertNotIn("seller", repr(selection).casefold())

    def test_selector_uses_exact_identity_and_size_without_normalization(self) -> None:
        with patched_operational_matrix():
            with self.assertRaises(binding_selector.SingleSkuPilotBindingError) as caught:
                binding_selector.select_single_sku_pilot_binding(
                    artwork_id=f" {PILOT_ARTWORK_ID} ",
                    size_cm=binding_selector.PILOT_SIZE_CM,
                )
        self.assertEqual(caught.exception.code, binding_selector.EXACT_RECORD_UNAVAILABLE)
        self.assertNotIn(PILOT_ARTWORK_ID, str(caught.exception))

        with patched_operational_matrix():
            with self.assertRaises(binding_selector.SingleSkuPilotBindingError) as caught:
                binding_selector.select_single_sku_pilot_binding(
                    artwork_id=PILOT_ARTWORK_ID,
                    size_cm=(27, 35),
                )
        self.assertEqual(caught.exception.code, binding_selector.EXACT_RECORD_UNAVAILABLE)

    def test_direct_selector_rejects_other_size_and_accepted_artwork_before_matrix(
        self,
    ) -> None:
        matrix = binding_selector.binding_applier._load_accepted_matrix(
            binding_selector.binding_applier.ACCEPTED_MATRIX_PATH
        )
        upload_records, wb_by_article = (
            binding_selector.binding_applier._matrix_authoritative_records(matrix)
        )
        accepted_bindings = binding_selector.binding_applier._build_bindings(
            matrix,
            upload_records,
            wb_by_article,
        )
        self.assertIn(int(OTHER_ACCEPTED_ARTWORK_ID), accepted_bindings)

        requests = (
            (PILOT_ARTWORK_ID, (44, 55)),
            (OTHER_ACCEPTED_ARTWORK_ID, binding_selector.PILOT_SIZE_CM),
        )
        for artwork_id, size_cm in requests:
            with self.subTest(request="redacted"), patch.object(
                binding_selector.binding_applier,
                "_load_accepted_matrix",
                side_effect=AssertionError("matrix must remain unopened"),
            ) as load_matrix:
                with self.assertRaises(
                    binding_selector.SingleSkuPilotBindingError
                ) as caught:
                    binding_selector.select_single_sku_pilot_binding(
                        artwork_id=artwork_id,
                        size_cm=size_cm,
                    )
            load_matrix.assert_not_called()
            self.assertEqual(
                caught.exception.code,
                binding_selector.EXACT_RECORD_UNAVAILABLE,
            )
            self.assertEqual(
                str(caught.exception),
                binding_selector.EXACT_RECORD_UNAVAILABLE,
            )
            self.assertNotIn(artwork_id, str(caught.exception))

    def test_assigned_wb_record_is_rejected_by_exact_pilot_selector(self) -> None:
        with patched_operational_matrix(wb_assigned=True):
            with self.assertRaises(
                binding_selector.SingleSkuPilotBindingError
            ) as caught:
                binding_selector.select_single_sku_pilot_binding(
                    artwork_id=PILOT_ARTWORK_ID,
                    size_cm=binding_selector.PILOT_SIZE_CM,
                )
        self.assertEqual(
            caught.exception.code,
            binding_selector.BOUND_PRODUCT_INVALID,
        )
        self.assertEqual(
            str(caught.exception),
            binding_selector.BOUND_PRODUCT_INVALID,
        )

    def test_binding_capability_is_safe_frozen_unforgeable_and_revalidated(self) -> None:
        self.assertEqual(PILOT_ARTWORK_ID, "1042")
        self.assertEqual(binding_selector.PILOT_SIZE_CM, (28, 35))
        self.assertIn(
            "decisions/2026-08-11-one-exact-sku-pilot.md",
            SELECTOR_PATH.read_text(encoding="utf-8"),
        )
        valid = binding_selector._new_selection(
            physical_format_plan=synthetic_physical_plan(),
            wb_assigned_count=0,
        )
        valid = binding_selector.validate_single_sku_pilot_binding_selection(valid)
        self.assertNotIn(PILOT_ARTWORK_ID, repr(valid))
        with self.assertRaises(FrozenInstanceError):
            valid._wb_assigned_count = 1
        with self.assertRaises(binding_selector.SingleSkuPilotBindingError) as caught:
            binding_selector.validate_single_sku_pilot_binding_selection(object())
        self.assertEqual(caught.exception.code, binding_selector.INTERNAL_INVARIANT_FAILED)

        empty_exact_type = object.__new__(
            binding_selector.SingleSkuPilotBindingSelection
        )
        self.assertNotIn(PILOT_ARTWORK_ID, repr(empty_exact_type))
        with self.assertRaises(
            binding_selector.SingleSkuPilotBindingError
        ) as caught:
            binding_selector.validate_single_sku_pilot_binding_selection(
                empty_exact_type
            )
        self.assertEqual(
            caught.exception.code,
            binding_selector.INTERNAL_INVARIANT_FAILED,
        )

        forged_exact_type = object.__new__(
            binding_selector.SingleSkuPilotBindingSelection
        )
        object.__setattr__(
            forged_exact_type,
            "_physical_format_plan",
            synthetic_physical_plan(),
        )
        object.__setattr__(forged_exact_type, "_wb_assigned_count", 0)
        object.__setattr__(forged_exact_type, "_capability", object())
        with self.assertRaises(
            binding_selector.SingleSkuPilotBindingError
        ) as caught:
            binding_selector.validate_single_sku_pilot_binding_selection(
                forged_exact_type
            )
        self.assertEqual(
            caught.exception.code,
            binding_selector.INTERNAL_INVARIANT_FAILED,
        )

        poisoned_count = binding_selector._new_selection(
            physical_format_plan=synthetic_physical_plan(),
            wb_assigned_count=0,
        )
        poisoned_sentinel = "SYNTHETIC-PRIVATE-CAPABILITY-SENTINEL"
        object.__setattr__(poisoned_count, "_wb_assigned_count", poisoned_sentinel)
        self.assertNotIn(poisoned_sentinel, repr(poisoned_count))
        with self.assertRaises(
            binding_selector.SingleSkuPilotBindingError
        ) as caught:
            binding_selector.validate_single_sku_pilot_binding_selection(
                poisoned_count
            )
        self.assertEqual(
            caught.exception.code,
            binding_selector.INTERNAL_INVARIANT_FAILED,
        )

        forged_assigned = binding_selector._new_selection(
            physical_format_plan=synthetic_physical_plan(),
            wb_assigned_count=1,
        )
        with self.assertRaises(
            binding_selector.SingleSkuPilotBindingError
        ) as caught:
            binding_selector.validate_single_sku_pilot_binding_selection(
                forged_assigned
            )
        self.assertEqual(
            caught.exception.code,
            binding_selector.INTERNAL_INVARIANT_FAILED,
        )

        invalid = binding_selector._new_selection(
            physical_format_plan=object(),  # type: ignore[arg-type]
            wb_assigned_count=0,
        )
        with self.assertRaises(binding_selector.SingleSkuPilotBindingError) as caught:
            binding_selector.validate_single_sku_pilot_binding_selection(invalid)
        self.assertEqual(caught.exception.code, binding_selector.INTERNAL_INVARIANT_FAILED)

        forged_plans = (
            synthetic_physical_plan(artwork_id=OTHER_ACCEPTED_ARTWORK_ID),
            synthetic_physical_plan(selected_index=2),
        )
        for forged_plan in forged_plans:
            forged = binding_selector._new_selection(
                physical_format_plan=forged_plan,
                wb_assigned_count=0,
            )
            with self.assertRaises(
                binding_selector.SingleSkuPilotBindingError
            ) as caught:
                binding_selector.validate_single_sku_pilot_binding_selection(
                    forged
                )
            self.assertEqual(
                caught.exception.code,
                binding_selector.INTERNAL_INVARIANT_FAILED,
            )
            self.assertEqual(
                str(caught.exception),
                binding_selector.INTERNAL_INVARIANT_FAILED,
            )


class SingleSkuSourcePreflightTests(unittest.TestCase):
    def test_public_api_pins_repository_root_and_exposes_no_override(self) -> None:
        parameters = inspect.signature(
            preflight.run_single_sku_source_preflight
        ).parameters
        self.assertEqual(tuple(parameters), ("source_locator",))

        forged_locator = object.__new__(preflight.SingleSkuLocatorSelection)
        object.__setattr__(
            forged_locator,
            "source",
            "SYNTHETIC-PRIVATE-LOCATOR-SENTINEL",
        )
        self.assertNotIn("SYNTHETIC-PRIVATE", repr(forged_locator))
        assert_code(
            self,
            preflight.LOCATOR_SELECTION_INVALID,
            lambda: preflight._read_locator(forged_locator),
        )

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(root)
            with patch.object(
                preflight,
                "REPOSITORY_ROOT",
                root,
            ), patched_preflight_binding():
                assert_code(
                    self,
                    preflight.SOURCE_ROOT_INVALID,
                    lambda: preflight.run_single_sku_source_preflight(
                        source_locator=locator_path,
                    ),
                )

    def test_unassigned_wb_passes_integrity_only_with_every_execution_locked(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _ = build_fixture(root)
            before = tree_fingerprint(root)
            with patched_preflight_binding(wb_assigned=False):
                result = preflight.run_single_sku_source_preflight(
                    source_locator=locator_path,
                )
            after = tree_fingerprint(root)
        self.assertEqual(before, after)
        self.assertEqual(result["status"], preflight.PREFLIGHT_STATUS)
        self.assertEqual(result["bound_product_count"], 1)
        self.assertEqual(result["bound_size_count"], 6)
        self.assertEqual(result["selected_size_count"], 1)
        self.assertEqual(result["blocked_size_count"], 5)
        self.assertEqual(result["source_count"], 1)
        self.assertEqual(result["distinct_source_digest_count"], 1)
        self.assertEqual(result["verified_source_count"], 1)
        self.assertEqual(result["wb_assigned_count"], 0)
        self.assertEqual(result["wb_unassigned_count"], 1)
        for key in (
            "source_content_reviewed_count",
            "source_provenance_approved_count",
            "visual_qa_pass_count",
            "render_execution_allowed_count",
            "package_execution_allowed_count",
            "wb_action_allowed_count",
            "publication_allowed_count",
            "push_allowed_count",
            "release_execution_allowed_count",
        ):
            self.assertEqual(result[key], 0)
        rendered = json.dumps(result, sort_keys=True)
        self.assertNotIn(PILOT_ARTWORK_ID, rendered)
        self.assertNotIn(str(root), rendered)
        self.assertNotIn("sha256", rendered.casefold())
        self.assertNotIn("path", rendered.casefold())
        for key, value in result.items():
            if key not in {"version", "status"}:
                self.assertIs(type(value), int)

    def test_verified_request_rejects_foreign_and_same_artwork_handle_substitution(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(root)
            with patched_preflight_binding():
                request = preflight.prepare_single_sku_verified_source_request(
                    source_locator=locator_path
                )
                original = request._source_handle
                foreign = source_locator_runtime._new_handle(
                    artwork_identity_sha256=(
                        source_locator_runtime._artwork_identity_commitment(
                            OTHER_ACCEPTED_ARTWORK_ID,
                            code=source_locator_runtime.INTERNAL_INVARIANT_FAILED,
                        )
                    ),
                    size_cm=original.size_cm,
                    source_sha256=original.source_sha256,
                    source_extent_px=original.source_extent_px,
                    source_role=original.source_role,
                    path=original._path,
                    source_root=original._source_root,
                    repository_root=original._repository_root,
                )
                object.__setattr__(request, "_source_handle", foreign)
                assert_code(
                    self,
                    preflight.UNEXPECTED_FAILURE,
                    lambda: preflight.validate_single_sku_verified_source_request(
                        request
                    ),
                )

                request = preflight.prepare_single_sku_verified_source_request(
                    source_locator=locator_path
                )
                original = request._source_handle
                substituted = source_locator_runtime._new_handle(
                    artwork_identity_sha256=original._artwork_identity_sha256,
                    size_cm=original.size_cm,
                    source_sha256=original.source_sha256,
                    source_extent_px=original.source_extent_px,
                    source_role=original.source_role,
                    path=original._path.with_name("substituted.png"),
                    source_root=original._source_root,
                    repository_root=original._repository_root,
                )
                object.__setattr__(request, "_source_handle", substituted)
                assert_code(
                    self,
                    preflight.UNEXPECTED_FAILURE,
                    lambda: preflight.validate_single_sku_verified_source_request(
                        request
                    ),
                )

    def test_assigned_wb_is_blocked_before_source_bytes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(root)
            with patched_operational_matrix(wb_assigned=True), patch.object(
                source_locator_runtime,
                "_inspect_source",
            ) as inspect_source:
                assert_code(
                    self,
                    preflight.MATRIX_BINDING_INVALID,
                    lambda: preflight.run_single_sku_source_preflight(
                        source_locator=locator_path,
                    ),
                )
            inspect_source.assert_not_called()

    def test_four_by_five_pixels_never_choose_between_same_ratio_sizes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(root, size_index=2)
            with patch.object(
                binding_selector.binding_applier,
                "_load_accepted_matrix",
                side_effect=AssertionError("matrix must remain unopened"),
            ) as load_matrix, patch.object(
                source_locator_runtime,
                "_inspect_source",
            ) as inspect_source:
                assert_code(
                    self,
                    preflight.MATRIX_BINDING_INVALID,
                    lambda: preflight.run_single_sku_source_preflight(
                        source_locator=locator_path,
                    ),
                )
            load_matrix.assert_not_called()
            inspect_source.assert_not_called()
        self.assertEqual(ACCEPTED_SIZES[0][0] * ACCEPTED_SIZES[2][1],
                         ACCEPTED_SIZES[2][0] * ACCEPTED_SIZES[0][1])

    def test_other_exact_four_by_five_extent_is_rejected_before_source_bytes(
        self,
    ) -> None:
        other_extent = (800, 1000)
        self.assertEqual(other_extent[0] * 5, other_extent[1] * 4)
        self.assertNotEqual(other_extent, preflight.PILOT_SOURCE_EXTENT_PX)
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, sources, locator_path, payload = build_fixture(root)
            target = sources / payload["record"]["relative_path"]
            content = png_bytes(*other_extent)
            target.write_bytes(content)
            changed = copy.deepcopy(payload)
            changed["record"]["sha256"] = hashlib.sha256(content).hexdigest()
            changed["record"]["width_px"] = other_extent[0]
            changed["record"]["height_px"] = other_extent[1]
            write_json(locator_path, changed)
            with patched_preflight_binding(), patch.object(
                source_locator_runtime,
                "_inspect_source",
            ) as inspect_source:
                assert_code(
                    self,
                    preflight.SOURCE_DIMENSIONS_MISMATCH,
                    lambda: preflight.run_single_sku_source_preflight(
                        source_locator=locator_path,
                    ),
                )
            inspect_source.assert_not_called()

    def test_matrix_selector_runs_before_any_source_image_bytes_are_opened(self) -> None:
        events: list[str] = []
        selection = binding_selector._new_selection(
            physical_format_plan=synthetic_physical_plan(),
            wb_assigned_count=0,
        )
        selection = binding_selector.validate_single_sku_pilot_binding_selection(selection)
        original_inspect = source_locator_runtime._inspect_source

        def select_binding(**_kwargs: object):
            events.append("matrix-selector")
            return selection

        def inspect_source(*args: object, **kwargs: object):
            events.append("source-bytes")
            return original_inspect(*args, **kwargs)

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _ = build_fixture(root)
            with patch.object(
                binding_selector,
                "select_single_sku_pilot_binding",
                side_effect=select_binding,
            ), patch.object(
                source_locator_runtime,
                "_inspect_source",
                side_effect=inspect_source,
            ):
                preflight.run_single_sku_source_preflight(
                    source_locator=locator_path,
                )
        self.assertEqual(events, ["matrix-selector", "source-bytes"])

    def test_missing_marker_and_reparse_root_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, _ = build_fixture(root)
            (sources / source_locator_runtime.CONTROLLED_ROOT_MARKER).unlink()
            with patched_preflight_binding():
                assert_code(
                    self,
                    preflight.SOURCE_ROOT_INVALID,
                    lambda: preflight.run_single_sku_source_preflight(
                        source_locator=locator_path,
                    ),
                )

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, sources, locator_path, _ = build_fixture(root)
            original = source_locator_runtime._is_reparse_point

            def pretend_root_is_reparse(
                path: Path,
                status: os.stat_result | None = None,
            ) -> bool:
                if Path(path) == sources:
                    return True
                return original(path, status)

            with patched_preflight_binding(), patch.object(
                source_locator_runtime,
                "_is_reparse_point",
                side_effect=pretend_root_is_reparse,
            ):
                assert_code(
                    self,
                    preflight.SOURCE_ROOT_INVALID,
                    lambda: preflight.run_single_sku_source_preflight(
                        source_locator=locator_path,
                    ),
                )

    def test_hash_dimensions_crc_and_exact_aspect_fail_closed(self) -> None:
        cases: list[tuple[str, object]] = []

        def hash_defect(root: Path, _sources: Path, locator_path: Path, payload: dict) -> None:
            changed = copy.deepcopy(payload)
            changed["record"]["sha256"] = "f" * 64
            write_json(locator_path, changed)

        cases.append((preflight.SOURCE_HASH_MISMATCH, hash_defect))

        def dimensions_defect(
            root: Path, _sources: Path, locator_path: Path, payload: dict
        ) -> None:
            changed = copy.deepcopy(payload)
            changed["record"]["width_px"] += 1
            write_json(locator_path, changed)

        cases.append((preflight.SOURCE_DIMENSIONS_MISMATCH, dimensions_defect))

        def crc_defect(root: Path, sources: Path, locator_path: Path, payload: dict) -> None:
            target = sources / payload["record"]["relative_path"]
            corrupt = bytearray(target.read_bytes())
            corrupt[-5] ^= 1
            target.write_bytes(corrupt)
            changed = copy.deepcopy(payload)
            changed["record"]["sha256"] = hashlib.sha256(corrupt).hexdigest()
            write_json(locator_path, changed)

        cases.append((preflight.SOURCE_FILE_INVALID, crc_defect))

        def aspect_defect(root: Path, sources: Path, locator_path: Path, payload: dict) -> None:
            target = sources / payload["record"]["relative_path"]
            incompatible = png_bytes(57, 70)
            target.write_bytes(incompatible)
            changed = copy.deepcopy(payload)
            changed["record"]["sha256"] = hashlib.sha256(incompatible).hexdigest()
            changed["record"]["width_px"] = 57
            changed["record"]["height_px"] = 70
            write_json(locator_path, changed)

        for expected, mutate in cases:
            with self.subTest(code=expected), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                repository, sources, locator_path, payload = build_fixture(root)
                mutate(root, sources, locator_path, payload)  # type: ignore[operator]
                with patched_preflight_binding():
                    assert_code(
                        self,
                        expected,
                        lambda: preflight.run_single_sku_source_preflight(
                            source_locator=locator_path,
                        ),
                    )

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, sources, locator_path, payload = build_fixture(root)
            aspect_defect(root, sources, locator_path, payload)
            with patch.object(
                preflight,
                "PILOT_SOURCE_EXTENT_PX",
                (57, 70),
            ), patched_preflight_binding():
                assert_code(
                    self,
                    preflight.SOURCE_GEOMETRY_INCOMPATIBLE,
                    lambda: preflight.run_single_sku_source_preflight(
                        source_locator=locator_path,
                    ),
                )

    def test_environment_selection_and_cli_output_are_safe(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, _, locator_path, _ = build_fixture(root)
            with patch.dict(
                os.environ,
                {preflight.LOCATOR_ENV: str(locator_path)},
                clear=False,
            ), patched_preflight_binding():
                result = preflight.run_single_sku_source_preflight(
                    source_locator=None,
                )
        self.assertEqual(result["verified_source_count"], 1)

        safe_result = dict(result)
        stdout = StringIO()
        with patch.object(
            preflight,
            "run_single_sku_source_preflight",
            return_value=safe_result,
        ), redirect_stdout(stdout):
            return_code = preflight._main([])
        self.assertEqual(return_code, 0)
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload, safe_result)
        self.assertNotIn("path", stdout.getvalue().casefold())
        self.assertNotIn("sha256", stdout.getvalue().casefold())

    def test_cli_failures_are_value_free_and_have_no_traceback(self) -> None:
        sentinel = "SYNTHETIC-UNKNOWN-ARGUMENT"
        stderr = StringIO()
        with redirect_stderr(stderr):
            return_code = preflight.main([f"--{sentinel}"])
        self.assertEqual(return_code, 2)
        self.assertIn(preflight.ARGUMENTS_INVALID, stderr.getvalue())
        self.assertNotIn(sentinel, stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

        stderr = StringIO()
        with patch.object(
            preflight,
            "run_single_sku_source_preflight",
            side_effect=RuntimeError(sentinel),
        ), redirect_stderr(stderr):
            return_code = preflight.main([])
        self.assertEqual(return_code, 3)
        self.assertIn(preflight.UNEXPECTED_FAILURE, stderr.getvalue())
        self.assertNotIn(sentinel, stderr.getvalue())
        self.assertNotIn("RuntimeError", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

    def test_invalid_utf8_json_and_path_sentinels_are_never_echoed(self) -> None:
        sentinel = "SYNTHETIC-PRIVATE-PATH-SENTINEL"
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(root)
            locator_path.write_bytes(b"\xff\xfe" + sentinel.encode("utf-8"))
            stderr = StringIO()
            with redirect_stderr(stderr):
                return_code = preflight.main(
                    ["--source-locator", str(locator_path)]
                )
        self.assertEqual(return_code, 2)
        self.assertIn(preflight.LOCATOR_JSON_INVALID, stderr.getvalue())
        self.assertNotIn(sentinel, stderr.getvalue())
        self.assertNotIn(str(locator_path), stderr.getvalue())
        self.assertNotIn("Unicode", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, _ = build_fixture(root)
            locator_path.write_text(
                '{"version":"1.0","record":' + sentinel,
                encoding="utf-8",
            )
            stderr = StringIO()
            with redirect_stderr(stderr):
                return_code = preflight.main(
                    ["--source-locator", str(locator_path)]
                )
        self.assertEqual(return_code, 2)
        self.assertIn(preflight.LOCATOR_JSON_INVALID, stderr.getvalue())
        self.assertNotIn(sentinel, stderr.getvalue())
        self.assertNotIn(str(locator_path), stderr.getvalue())
        self.assertNotIn("JSONDecodeError", stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

        with tempfile.TemporaryDirectory() as raw:
            missing = Path(raw) / f"{sentinel}.json"
            stderr = StringIO()
            with redirect_stderr(stderr):
                return_code = preflight.main(
                    ["--source-locator", str(missing)]
                )
        self.assertEqual(return_code, 2)
        self.assertIn(preflight.LOCATOR_SELECTION_INVALID, stderr.getvalue())
        self.assertNotIn(sentinel, stderr.getvalue())
        self.assertNotIn(str(missing), stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locator_path, payload = build_fixture(root)
            changed = copy.deepcopy(payload)
            changed["record"]["relative_path"] = f"../{sentinel}.png"
            write_json(locator_path, changed)
            stderr = StringIO()
            with patched_preflight_binding(), redirect_stderr(stderr):
                return_code = preflight.main(
                    ["--source-locator", str(locator_path)]
                )
        self.assertEqual(return_code, 2)
        self.assertIn(preflight.SOURCE_FILE_INVALID, stderr.getvalue())
        self.assertNotIn(sentinel, stderr.getvalue())
        self.assertNotIn(str(locator_path), stderr.getvalue())
        self.assertNotIn("Traceback", stderr.getvalue())

    def test_modules_are_no_render_no_network_and_no_write_surface(self) -> None:
        for module_path in (MODULE_PATH, SELECTOR_PATH):
            source = module_path.read_text(encoding="utf-8-sig")
            tree = ast.parse(source, filename=str(module_path))
            imports = {
                alias.name.split(".")[0]
                for node in ast.walk(tree)
                if isinstance(node, (ast.Import, ast.ImportFrom))
                for alias in node.names
            }
            self.assertTrue(
                {
                    "cv2",
                    "numpy",
                    "PIL",
                    "hero",
                    "project_generator",
                    "requests",
                    "socket",
                    "subprocess",
                    "openpyxl",
                }.isdisjoint(imports)
            )
            forbidden_calls = {
                "mkdir",
                "remove",
                "rename",
                "replace",
                "rmdir",
                "touch",
                "unlink",
                "write_bytes",
                "write_text",
            }
            called_attributes = {
                node.func.attr
                for node in ast.walk(tree)
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
            }
            self.assertTrue(forbidden_calls.isdisjoint(called_attributes))

    def test_schema_example_docs_and_exact_ignore_rule_are_safe(self) -> None:
        schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
        example_text = EXAMPLE_PATH.read_text(encoding="utf-8")
        docs = DOC_PATH.read_text(encoding="utf-8")
        ignore_lines = GITIGNORE_PATH.read_text(encoding="utf-8-sig").splitlines()

        self.assertEqual(schema["properties"]["version"]["const"], "1.0")
        self.assertFalse(schema["additionalProperties"])
        self.assertEqual(
            schema["properties"]["artwork_id"]["const"],
            PILOT_ARTWORK_ID,
        )
        record_schema = schema["properties"]["record"]["properties"]
        self.assertEqual(
            [
                item["const"]
                for item in record_schema["size_cm"]["prefixItems"]
            ],
            list(binding_selector.PILOT_SIZE_CM),
        )
        self.assertEqual(
            (
                record_schema["width_px"]["const"],
                record_schema["height_px"]["const"],
            ),
            preflight.PILOT_SOURCE_EXTENT_PX,
        )
        self.assertIn("<EXACT_BOUND_ARTWORK_ID>", example_text)
        self.assertIn("<ABSOLUTE_CONTROLLED_SOURCE_ROOT>", example_text)
        self.assertNotIn(PILOT_ARTWORK_ID, example_text)
        self.assertNotIn(OTHER_ACCEPTED_ARTWORK_ID, example_text)
        self.assertNotIn(str(preflight.PILOT_SOURCE_EXTENT_PX[0]), example_text)
        self.assertEqual(
            ignore_lines.count(
                "**/single_sku_source_geometry_locator.local.json"
            ),
            1,
        )
        self.assertNotIn(
            "**/single_sku_source_geometry_locator*.json",
            ignore_lines,
        )
        self.assertIn(source_locator_runtime.CONTROLLED_ROOT_MARKER, docs)
        self.assertIn(source_locator_runtime.CONTROLLED_ROOT_MARKER_TEXT.strip(), docs)
        self.assertIn("other five exact sizes remain explicitly blocked", docs)
        self.assertIn("Direct user authorization", docs)
        self.assertIn("WB_NOT_ASSIGNED", docs)
        self.assertIn("900 x 1125", docs)
        self.assertIn("no caller-supplied repository-root override", docs)

    def test_active_rules_allow_only_directly_authorized_no_write_preflight(self) -> None:
        runtime_rules = RUNTIME_AGENTS_PATH.read_text(encoding="utf-8-sig")
        config_rules = CONFIG_README_PATH.read_text(encoding="utf-8-sig")
        generator_readme = GENERATOR_README_PATH.read_text(encoding="utf-8-sig")
        for text in (runtime_rules, config_rules, generator_readme):
            self.assertIn("single_sku_source", text)
            self.assertIn("OpenCV", text)
            self.assertIn("Release", text)
        self.assertIn("After direct user authorization", runtime_rules)
        self.assertIn("five\n  non-selected sizes", runtime_rules)
        self.assertIn("WB_NOT_ASSIGNED", runtime_rules)
        self.assertIn("900 x 1125", runtime_rules)
        self.assertIn("does not use\n`product_data.local.json`", config_rules)
        self.assertIn("module-fixed repository boundary", config_rules)
        normalized_generator_readme = " ".join(generator_readme.split())
        self.assertIn("five blocked sizes", normalized_generator_readme)
        self.assertIn("does not modify or weaken", normalized_generator_readme)
        self.assertIn("WB_NOT_ASSIGNED", normalized_generator_readme)
        self.assertIn(
            "No populated six-size locator or complete six-size source set "
            "has been reviewed",
            normalized_generator_readme,
        )
        self.assertNotIn(
            "No populated locator or source content has been reviewed",
            normalized_generator_readme,
        )

    def test_candidate_does_not_replace_six_size_runtime_or_preflight(self) -> None:
        six_size_files = (
            "source_locator_runtime.py",
            "source_locator_preflight.py",
        )
        if CANDIDATE_ROOT.resolve() == CANONICAL_ROOT.resolve():
            for filename in six_size_files:
                with self.subTest(filename=filename):
                    self.assertTrue((CANDIDATE_RUNTIME / filename).is_file())
            return

        for filename in six_size_files:
            with self.subTest(filename=filename):
                self.assertFalse((CANDIDATE_RUNTIME / filename).exists())
                self.assertTrue((CANONICAL_RUNTIME / filename).is_file())


if __name__ == "__main__":
    unittest.main()
