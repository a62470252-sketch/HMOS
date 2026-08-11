from __future__ import annotations

import ast
import copy
from contextlib import contextmanager, redirect_stderr, redirect_stdout
from dataclasses import asdict
import hashlib
from io import StringIO
import json
import os
from pathlib import Path
import pickle
import struct
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib


CANDIDATE_ROOT = Path(__file__).resolve().parents[2]
CANDIDATE_RUNTIME = CANDIDATE_ROOT / "generator" / "runtime"
_configured_canonical_root = os.environ.get("HMOS_CANONICAL_TEST_ROOT")
if _configured_canonical_root is None:
    CANONICAL_ROOT = CANDIDATE_ROOT.resolve()
    CANONICAL_ROOT_SOURCE = "candidate"
else:
    CANONICAL_ROOT = Path(_configured_canonical_root).resolve()
    CANONICAL_ROOT_SOURCE = "environment"
if not (CANONICAL_ROOT / "generator" / "runtime" / "data_authority.py").is_file():
    raise RuntimeError("canonical test root is unavailable")
CANONICAL_RUNTIME = CANONICAL_ROOT / "generator" / "runtime"
CANONICAL_PIPELINE = CANONICAL_ROOT / "pipeline"
for item in (CANONICAL_RUNTIME, CANONICAL_PIPELINE, CANDIDATE_RUNTIME):
    sys.path.insert(0, str(item))

import data_authority  # noqa: E402
import single_sku_content_inspection as inspection  # noqa: E402
import single_sku_pilot_binding_selector_v1 as binding_selector  # noqa: E402
import single_sku_source_preflight as preflight  # noqa: E402
import source_geometry_authority  # noqa: E402
import source_locator_runtime  # noqa: E402


MODULE_PATH = CANDIDATE_RUNTIME / "single_sku_content_inspection.py"
PREFLIGHT_PATH = CANDIDATE_RUNTIME / "single_sku_source_preflight.py"
LOCATOR_RUNTIME_PATH = CANDIDATE_RUNTIME / "source_locator_runtime.py"


def png_chunk(name: bytes, content: bytes) -> bytes:
    crc = zlib.crc32(name)
    crc = zlib.crc32(content, crc) & 0xFFFFFFFF
    return struct.pack(">I", len(content)) + name + content + struct.pack(">I", crc)


def strict_png_bytes(
    *,
    width: int = 900,
    height: int = 1125,
    bit_depth: int = 8,
    color_type: int = 0,
    interlace: int = 0,
    ancillary: tuple[tuple[bytes, bytes], ...] = (),
    trailing: bytes = b"",
    row_filter: int = 0,
    inflated_suffix: bytes = b"",
    truncate_zlib: bool = False,
) -> bytes:
    channel_count = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color_type, 1)
    row = bytes((17,)) * (width * channel_count)
    rows = b"".join(bytes((row_filter,)) + row for _ in range(height))
    compressed = zlib.compress(rows + inflated_suffix)
    if truncate_zlib:
        compressed = compressed[:-2]
    ihdr = struct.pack(
        ">IIBBBBB",
        width,
        height,
        bit_depth,
        color_type,
        0,
        0,
        interlace,
    )
    return (
        b"\x89PNG\r\n\x1a\n"
        + png_chunk(b"IHDR", ihdr)
        + b"".join(png_chunk(name, value) for name, value in ancillary)
        + png_chunk(b"IDAT", compressed)
        + png_chunk(b"IEND", b"")
        + trailing
    )


def physical_plan() -> data_authority.PhysicalFormatPlan:
    return data_authority.PhysicalFormatPlan(
        version=str(data_authority.EXPECTED_BINDING_CONTRACT["version"]),
        status=str(data_authority.EXPECTED_BINDING_CONTRACT["status"]),
        matrix_sha256=str(
            data_authority.EXPECTED_BINDING_CONTRACT["matrix_sha256"]
        ),
        artwork_id=binding_selector.PILOT_ARTWORK_ID,
        group_profile_id="SYNTHETIC-PROFILE",
        format_code="VERTICAL",
        scene_key="vertical",
        orientation="Portrait",
        sizes_cm=binding_selector.ACCEPTED_VERTICAL_SIZES_CM,
        selected_size_cm=binding_selector.PILOT_SIZE_CM,
        release_execution_allowed=False,
    )


@contextmanager
def patched_binding():
    selection = binding_selector._new_selection(
        physical_format_plan=physical_plan(),
        wb_assigned_count=0,
    )
    selection = binding_selector.validate_single_sku_pilot_binding_selection(
        selection
    )
    with patch.object(
        binding_selector,
        "select_single_sku_pilot_binding",
        return_value=selection,
    ) as selected:
        yield selected


def build_fixture(root: Path, *, content: bytes | None = None) -> tuple[Path, Path, Path]:
    repository = root / "repository"
    sources = root / "controlled-sources"
    config = root / "local-config"
    repository.mkdir()
    sources.mkdir()
    config.mkdir()
    (sources / source_locator_runtime.CONTROLLED_ROOT_MARKER).write_bytes(
        source_locator_runtime.CONTROLLED_ROOT_MARKER_TEXT.encode("utf-8")
    )
    selected_content = content if content is not None else strict_png_bytes()
    source_path = sources / "synthetic-source.png"
    source_path.write_bytes(selected_content)
    locator = config / preflight.LOCAL_LOCATOR_FILENAME
    locator.write_text(
        json.dumps(
            {
                "version": preflight.LOCATOR_VERSION,
                "artwork_id": binding_selector.PILOT_ARTWORK_ID,
                "source_root": str(sources.resolve()),
                "record": {
                    "size_cm": list(binding_selector.PILOT_SIZE_CM),
                    "relative_path": source_path.name,
                    "sha256": hashlib.sha256(selected_content).hexdigest(),
                    "width_px": preflight.PILOT_SOURCE_EXTENT_PX[0],
                    "height_px": preflight.PILOT_SOURCE_EXTENT_PX[1],
                    "role": source_geometry_authority.SOURCE_EVIDENCE_ROLE,
                },
            },
            sort_keys=True,
        ),
        encoding="utf-8",
    )
    return repository, locator, source_path


def fingerprint(root: Path) -> dict[str, tuple[int, int, str]]:
    return {
        path.relative_to(root).as_posix(): (
            path.stat().st_size,
            path.stat().st_mtime_ns,
            hashlib.sha256(path.read_bytes()).hexdigest(),
        )
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


class SingleSkuContentInspectionTests(unittest.TestCase):
    def test_preparation_is_opaque_no_write_and_every_execution_stays_locked(self) -> None:
        if CANONICAL_ROOT_SOURCE == "candidate":
            self.assertIsNone(os.environ.get("HMOS_CANONICAL_TEST_ROOT"))
            self.assertEqual(CANONICAL_ROOT, CANDIDATE_ROOT.resolve())
        else:
            self.assertEqual(CANONICAL_ROOT_SOURCE, "environment")
            self.assertEqual(
                CANONICAL_ROOT,
                Path(os.environ["HMOS_CANONICAL_TEST_ROOT"]).resolve(),
            )
        self.assertEqual(binding_selector.PILOT_ARTWORK_ID, "1042")
        self.assertEqual(binding_selector.PILOT_SIZE_CM, (28, 35))
        self.assertEqual(
            inspection.SOURCE_USAGE_RIGHTS_STATUS,
            "SOURCE_USAGE_RIGHTS_USER_CONFIRMED",
        )
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, locator, _ = build_fixture(root)
            before = fingerprint(root)
            with patch.object(preflight, "REPOSITORY_ROOT", repository), patched_binding():
                ticket = inspection.prepare_single_sku_content_inspection(
                    source_locator=locator
                )
            after = fingerprint(root)
        self.assertEqual(before, after)
        self.assertEqual(ticket.worker_invocation_limit, 1)
        self.assertTrue(ticket.point_of_use_bytes_verified)
        self.assertTrue(ticket.strict_png_subset_validated)
        self.assertFalse(ticket.restricted_worker_manifest_validated)
        self.assertFalse(ticket.user_decode_unlock_recorded)
        self.assertFalse(ticket.real_decode_execution_allowed)
        self.assertFalse(ticket.source_content_reviewed)
        self.assertFalse(ticket.visual_qa_passed)
        self.assertFalse(ticket.render_execution_allowed)
        self.assertFalse(ticket.release_execution_allowed)
        rendered = repr(ticket)
        self.assertNotIn(str(root), rendered)
        self.assertNotIn(binding_selector.PILOT_ARTWORK_ID, rendered)
        summary = inspection.safe_content_inspection_summary(ticket)
        self.assertEqual(summary["status"], inspection.INSPECTION_STATUS)
        self.assertEqual(summary["strict_png_subset_pass_count"], 1)
        self.assertEqual(summary["decoded_source_count"], 0)
        for key, value in summary.items():
            if key not in {"version", "status"}:
                self.assertIs(type(value), int)
        serialized = json.dumps(summary, sort_keys=True)
        for forbidden in (
            str(root),
            binding_selector.PILOT_ARTWORK_ID,
            "sha256",
            "path",
            "pixel",
        ):
            self.assertNotIn(forbidden, serialized)
        with self.assertRaises(inspection.SingleSkuContentInspectionError) as caught:
            inspection.run_restricted_decode_worker(ticket)
        self.assertEqual(caught.exception.code, inspection.RESTRICTED_WORKER_LOCKED)

    def test_existing_preflight_summary_is_preserved_and_wrappers_hide_values(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, locator, _ = build_fixture(root)
            with patch.object(preflight, "REPOSITORY_ROOT", repository), patched_binding():
                result = preflight.run_single_sku_source_preflight(
                    source_locator=locator
                )
                request = preflight.prepare_single_sku_verified_source_request(
                    source_locator=locator
                )
                payload = preflight.reverify_single_sku_source_bytes(request)
        self.assertEqual(result["status"], preflight.PREFLIGHT_STATUS)
        self.assertEqual(result["source_count"], 1)
        self.assertEqual(result["blocked_size_count"], 5)
        self.assertEqual(result["source_content_reviewed_count"], 0)
        for rendered in (repr(request), repr(payload)):
            self.assertNotIn(str(root), rendered)
            self.assertNotIn(binding_selector.PILOT_ARTWORK_ID, rendered)
            self.assertNotIn("sha256", rendered.casefold())
            self.assertNotIn("synthetic-source", rendered)
        with self.assertRaises(TypeError):
            preflight.SingleSkuVerifiedSourceRequest()
        with self.assertRaises(TypeError):
            preflight.SingleSkuVerifiedSourcePayload()

    def test_all_source_bearing_opaque_values_deny_serialization_without_leak(self) -> None:
        sentinel_bytes = b"PRIVATE-PNG-BYTES-SERIALIZATION-SENTINEL"
        sentinel_path = Path("C:/PRIVATE-PATH-SERIALIZATION-SENTINEL/source.png")
        sentinel_digest = "decafbad" * 8
        sentinel_identity = "PRIVATE-IDENTITY-SERIALIZATION-SENTINEL"
        forbidden_text = (
            sentinel_bytes.decode("ascii"),
            str(sentinel_path),
            sentinel_digest,
            sentinel_identity,
        )

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, locator, _ = build_fixture(root)
            with patch.object(preflight, "REPOSITORY_ROOT", repository), patched_binding():
                single_selection = preflight.select_single_sku_locator_path(locator)
                request = preflight.prepare_single_sku_verified_source_request(
                    source_locator=locator
                )
                single_payload = preflight.reverify_single_sku_source_bytes(request)
                content = preflight._verified_single_sku_payload_bytes(single_payload)
                ticket = inspection._new_ticket(
                    verified_payload=single_payload,
                    png_profile=inspection._strict_png_profile(content),
                )
                handle = request._source_handle
                shared_payload = source_locator_runtime.read_verified_source_bytes(
                    handle
                )

        shared_selection = source_locator_runtime._new_selection(
            sentinel_path,
            "cli",
        )
        plan = source_locator_runtime._new_plan(
            version=source_locator_runtime.SOURCE_LOCATOR_VERSION,
            status=source_locator_runtime.SOURCE_LOCATOR_STATUS,
            binding_matrix_sha256=sentinel_digest,
            format_code="T1",
            sizes_cm=(binding_selector.PILOT_SIZE_CM,),
            handles=(handle,),
            source_geometry_plan=sentinel_identity,
            exact_artwork_identity_matched=True,
            dedicated_source_root_validated=True,
            exact_size_set_validated=True,
            source_files_hash_validated=True,
            source_files_png_container_validated=True,
            source_locator_validated=True,
            source_content_reviewed=False,
            source_provenance_approved=False,
            visual_qa_required=True,
            visual_qa_passed=False,
            render_execution_allowed=False,
            release_execution_allowed=False,
        )

        object.__setattr__(single_selection, "path", sentinel_path)
        object.__setattr__(handle, "source_sha256", sentinel_digest)
        object.__setattr__(handle, "_path", sentinel_path)
        object.__setattr__(handle, "_source_root", sentinel_path.parent)
        object.__setattr__(handle, "_repository_root", sentinel_path.parent.parent)
        object.__setattr__(shared_payload, "source_sha256", sentinel_digest)
        object.__setattr__(shared_payload, "content", sentinel_bytes)
        object.__setattr__(request, "_artwork_id", sentinel_identity)
        object.__setattr__(single_payload, "_content", sentinel_bytes)
        object.__setattr__(ticket, "_artwork_id", sentinel_identity)

        opaque_values = (
            shared_selection,
            handle,
            plan,
            shared_payload,
            single_selection,
            request,
            single_payload,
            ticket,
        )
        for value in opaque_values:
            with self.subTest(value_type=type(value).__name__):
                value_type = type(value)
                for method_name in (
                    "__copy__",
                    "__reduce__",
                    "__reduce_ex__",
                    "__getstate__",
                ):
                    self.assertIs(
                        getattr(value_type, method_name),
                        source_locator_runtime._deny_opaque_serialization,
                    )

                self.assertIs(copy.deepcopy(value), value)
                for protocol in range(-1, pickle.HIGHEST_PROTOCOL + 1):
                    with self.assertRaises(TypeError) as caught:
                        pickle.dumps(value, protocol=protocol)
                    self.assertEqual(
                        str(caught.exception),
                        source_locator_runtime.OPAQUE_SERIALIZATION_DENIED,
                    )
                    for forbidden in forbidden_text:
                        self.assertNotIn(forbidden, repr(caught.exception))
                with self.assertRaises(TypeError) as caught:
                    pickle.dumps(value)
                self.assertEqual(
                    str(caught.exception),
                    source_locator_runtime.OPAQUE_SERIALIZATION_DENIED,
                )

                state_operations = (
                    copy.copy,
                    lambda item: item.__getstate__(),
                    lambda item: item.__reduce__(),
                    lambda item: item.__reduce_ex__(pickle.HIGHEST_PROTOCOL),
                )
                for operation in state_operations:
                    with self.assertRaises(TypeError) as caught:
                        operation(value)
                    self.assertEqual(
                        str(caught.exception),
                        source_locator_runtime.OPAQUE_SERIALIZATION_DENIED,
                    )
                    for forbidden in forbidden_text:
                        self.assertNotIn(forbidden, repr(caught.exception))

                rendered = repr(value)
                generic_rendered = repr({"opaque": value})
                json_rendered = json.dumps({"opaque": rendered}, sort_keys=True)
                for forbidden in forbidden_text:
                    self.assertNotIn(forbidden, rendered)
                    self.assertNotIn(forbidden, generic_rendered)
                    self.assertNotIn(forbidden, json_rendered)

                generic_operations = (
                    json.dumps,
                    asdict,
                    vars,
                )
                for operation in generic_operations:
                    with self.assertRaises(TypeError) as caught:
                        operation(value)
                    for forbidden in forbidden_text:
                        self.assertNotIn(forbidden, repr(caught.exception))

    def test_exact_type_capability_spoofing_is_rejected(self) -> None:
        forged_request = object.__new__(preflight.SingleSkuVerifiedSourceRequest)
        object.__setattr__(forged_request, "_capability", preflight._REQUEST_CAPABILITY)
        with self.assertRaises(preflight.SingleSkuSourcePreflightError) as caught:
            preflight.validate_single_sku_verified_source_request(forged_request)
        self.assertEqual(caught.exception.code, preflight.UNEXPECTED_FAILURE)

        forged_payload = object.__new__(preflight.SingleSkuVerifiedSourcePayload)
        object.__setattr__(forged_payload, "_capability", preflight._PAYLOAD_CAPABILITY)
        with self.assertRaises(preflight.SingleSkuSourcePreflightError) as caught:
            preflight.validate_single_sku_verified_source_payload(forged_payload)
        self.assertEqual(caught.exception.code, preflight.UNEXPECTED_FAILURE)

        forged_ticket = object.__new__(inspection.SingleSkuContentInspectionTicket)
        object.__setattr__(forged_ticket, "_capability", inspection._TICKET_CAPABILITY)
        with self.assertRaises(inspection.SingleSkuContentInspectionError) as caught:
            inspection.validate_content_inspection_ticket(forged_ticket)
        self.assertEqual(caught.exception.code, inspection.TICKET_INVALID)

        forged_shared = object.__new__(source_locator_runtime.VerifiedSourcePayload)
        object.__setattr__(
            forged_shared,
            "_capability",
            source_locator_runtime._PAYLOAD_CAPABILITY,
        )
        with self.assertRaises(source_locator_runtime.SourceLocatorError) as caught:
            source_locator_runtime.validate_verified_source_payload(forged_shared)
        self.assertEqual(caught.exception.code, source_locator_runtime.INTERNAL_INVARIANT_FAILED)

    def test_point_of_use_identity_mismatch_is_detected_before_payload(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, locator, _ = build_fixture(root)
            with patch.object(preflight, "REPOSITORY_ROOT", repository), patched_binding():
                request = preflight.prepare_single_sku_verified_source_request(
                    source_locator=locator
                )
                original = source_locator_runtime._file_identity
                calls = 0

                def changed_last(status: os.stat_result) -> tuple[object, ...]:
                    nonlocal calls
                    calls += 1
                    identity = original(status)
                    if calls == 4:
                        return identity + ("changed",)
                    return identity

                with patch.object(
                    source_locator_runtime,
                    "_file_identity",
                    side_effect=changed_last,
                ):
                    with self.assertRaises(
                        preflight.SingleSkuSourcePreflightError
                    ) as caught:
                        preflight.reverify_single_sku_source_bytes(request)
        self.assertEqual(caught.exception.code, preflight.SOURCE_FILE_INVALID)
        self.assertGreaterEqual(calls, 4)

    def test_matrix_then_source_order_and_early_matrix_failure(self) -> None:
        events: list[str] = []
        original_inspect = source_locator_runtime._inspect_source
        selection = binding_selector._new_selection(
            physical_format_plan=physical_plan(),
            wb_assigned_count=0,
        )
        selection = binding_selector.validate_single_sku_pilot_binding_selection(
            selection
        )

        def select_binding(**_kwargs: object):
            events.append("matrix")
            return selection

        def inspect_source(*args: object, **kwargs: object):
            events.append("source")
            return original_inspect(*args, **kwargs)

        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, locator, _ = build_fixture(root)
            with patch.object(preflight, "REPOSITORY_ROOT", repository), patch.object(
                binding_selector,
                "select_single_sku_pilot_binding",
                side_effect=select_binding,
            ), patch.object(
                source_locator_runtime,
                "_inspect_source",
                side_effect=inspect_source,
            ):
                inspection.prepare_single_sku_content_inspection(
                    source_locator=locator
                )
        self.assertEqual(events, ["matrix", "source", "matrix", "source"])

        events.clear()
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            repository, locator, _ = build_fixture(root)
            with patch.object(preflight, "REPOSITORY_ROOT", repository), patch.object(
                binding_selector,
                "select_single_sku_pilot_binding",
                side_effect=binding_selector.SingleSkuPilotBindingError(
                    binding_selector.MATRIX_AUTHORITY_INVALID
                ),
            ), patch.object(
                source_locator_runtime,
                "_inspect_source",
            ) as inspect_source:
                with self.assertRaises(
                    inspection.SingleSkuContentInspectionError
                ) as caught:
                    inspection.prepare_single_sku_content_inspection(
                        source_locator=locator
                    )
        self.assertEqual(caught.exception.code, inspection.SOURCE_REQUEST_INVALID)
        inspect_source.assert_not_called()

    def test_strict_png_subset_rejects_metadata_apng_trailing_and_unsafe_modes(self) -> None:
        accepted = (
            (0, "GRAY", 900 * 1125),
            (2, "RGB", 900 * 1125 * 3),
            (6, "RGBA", 900 * 1125 * 4),
        )
        for color_type, layout, byte_count in accepted:
            with self.subTest(color_type=color_type):
                self.assertEqual(
                    inspection._strict_png_profile(
                        strict_png_bytes(color_type=color_type)
                    ),
                    (900, 1125, layout, byte_count),
                )
        rejected = (
            strict_png_bytes(ancillary=((b"tEXt", b"metadata"),)),
            strict_png_bytes(ancillary=((b"acTL", struct.pack(">II", 1, 0)),)),
            strict_png_bytes(trailing=b"TRAILING"),
            strict_png_bytes(bit_depth=16),
            strict_png_bytes(interlace=1),
            strict_png_bytes(color_type=3),
            strict_png_bytes(color_type=4),
            strict_png_bytes(width=899),
            strict_png_bytes(row_filter=5),
            strict_png_bytes(inflated_suffix=b"EXCESS"),
            strict_png_bytes(truncate_zlib=True),
        )
        for content in rejected:
            with self.subTest(length=len(content)):
                with self.assertRaises(
                    inspection.SingleSkuContentInspectionError
                ) as caught:
                    inspection._strict_png_profile(content)
                self.assertEqual(caught.exception.code, inspection.STRICT_PNG_REJECTED)

    def test_pure_future_array_result_validator_has_no_decode_authority(self) -> None:
        profile = (900, 1125, "RGBA", 4_050_000)
        exact = {
            "width_px": 900,
            "height_px": 1125,
            "dtype": "uint8",
            "channel_layout": "RGBA",
            "contiguous": True,
            "byte_count": 4_050_000,
        }
        self.assertEqual(
            inspection._validate_decoded_array_result(
                exact,
                expected_profile=profile,
            ),
            profile,
        )
        defects = (
            {**exact, "dtype": "uint16"},
            {**exact, "channel_layout": "BGR"},
            {**exact, "contiguous": False},
            {**exact, "byte_count": 1},
            {**exact, "module_origin": "outside"},
            {**exact, "decoder_version": "wrong"},
            {**exact, "gui": "enabled"},
        )
        for defect in defects:
            with self.assertRaises(
                inspection.SingleSkuContentInspectionError
            ) as caught:
                inspection._validate_decoded_array_result(
                    defect,
                    expected_profile=profile,
                )
            self.assertEqual(caught.exception.code, inspection.DECODE_RESULT_INVALID)
        self.assertEqual(inspection.REQUIRED_FUTURE_WORKER_FLAGS, ("-I", "-S", "-B"))
        self.assertTrue(inspection.RESTRICTED_WORKER_MANIFEST_REQUIRED)
        self.assertEqual(
            inspection.REQUIRED_FUTURE_WORKER_SANDBOX,
            "WINDOWS_APPCONTAINER_NO_CAPABILITIES",
        )
        self.assertEqual(
            inspection.REQUIRED_FUTURE_WORKER_BUNDLE,
            "SELF_CONTAINED_PYTHON_NUMPY_OPENCV",
        )
        self.assertFalse(inspection.CURRENT_ISOLATED_TARGET_IS_TRUST_ANCHOR)

    def test_production_module_has_no_native_decoder_or_write_network_surface(self) -> None:
        source = MODULE_PATH.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(MODULE_PATH))
        imports = {
            alias.name.split(".", 1)[0]
            for node in ast.walk(tree)
            if isinstance(node, (ast.Import, ast.ImportFrom))
            for alias in node.names
        }
        self.assertTrue(
            imports.isdisjoint(
                {
                    "cv2",
                    "numpy",
                    "PIL",
                    "hero",
                    "project_generator",
                    "runtime_config",
                    "requests",
                    "socket",
                    "subprocess",
                    "tempfile",
                    "openpyxl",
                    "ctypes",
                    "importlib",
                }
            )
        )
        forbidden_calls = {
            "mkdir",
            "open",
            "remove",
            "rename",
            "replace",
            "rmdir",
            "touch",
            "unlink",
            "write_bytes",
            "write_text",
        }
        called = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertTrue(forbidden_calls.isdisjoint(called))
        for forbidden in (
            ".imread(",
            ".imdecode(",
            ".imwrite(",
            ".imencode(",
            ".imshow(",
            "real_decode_execution_allowed=True",
            "render_execution_allowed=True",
            "release_execution_allowed=True",
        ):
            self.assertNotIn(forbidden, source)

    def test_cli_is_aggregate_locked_and_rejects_loader_arguments_without_echo(self) -> None:
        stdout = StringIO()
        stderr = StringIO()
        with redirect_stdout(stdout), redirect_stderr(stderr):
            result = inspection.main([])
        self.assertEqual(result, 0)
        payload = json.loads(stdout.getvalue())
        self.assertEqual(payload, inspection.blocked_content_inspection_summary())
        self.assertEqual(payload["status"], inspection.INSPECTION_STATUS)
        self.assertEqual(payload["decoded_source_count"], 0)
        self.assertEqual(payload["real_decode_execution_allowed_count"], 0)
        self.assertEqual(stderr.getvalue(), "")

        sentinel = "PRIVATE-OPENCV-ROOT-SENTINEL"
        for option in ("--opencv-root", "--opencv-version", "--gui"):
            stdout = StringIO()
            stderr = StringIO()
            with redirect_stdout(stdout), redirect_stderr(stderr):
                result = inspection.main([option, sentinel])
            self.assertEqual(result, 2)
            self.assertIn(inspection.ARGUMENTS_INVALID, stderr.getvalue())
            self.assertNotIn(sentinel, stderr.getvalue())
            self.assertNotIn("Traceback", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
