from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import stat
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import Mock, patch


PIPELINE = Path(__file__).resolve().parents[1]
EXAMPLE_LOCATOR = PIPELINE / "source_locator.example.json"
APPLIER_PATH = PIPELINE / "profile_size_wb_binding_applier_v1.py"
sys.path.insert(0, str(PIPELINE))

import binding_runtime  # noqa: E402
import profile_size_wb_binding_applier_v1 as applier  # noqa: E402


def write_json(path: Path, value: object) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False), encoding="utf-8")
    return path


def make_locator_tree(root: Path, name: str = "local"):
    base = root / name
    repository = base / "repository"
    generator = repository / "generator" / "runtime"
    registry = repository / "registry" / "registry.xlsx"
    sources = base / "authoritative-sources"
    uploads = sources / "uploads"
    wb_export = sources / "wb-export.xlsx"
    profile_staging = base / "profile-staging"
    profiles = profile_staging / "generator_profiles"
    generator.mkdir(parents=True)
    registry.parent.mkdir(parents=True)
    uploads.mkdir(parents=True)
    profiles.mkdir(parents=True)
    (profile_staging / binding_runtime.PROFILE_STAGING_MARKER).write_bytes(
        binding_runtime.PROFILE_STAGING_MARKER_BYTES
    )
    (generator / "hero.py").write_text("# synthetic\n", encoding="utf-8")
    (generator / "project_generator.py").write_text("# synthetic\n", encoding="utf-8")
    registry.write_bytes(b"synthetic-registry")
    wb_export.write_bytes(b"synthetic-wb")
    (uploads / "upload.xlsx").write_bytes(b"synthetic-upload")
    payload = {
        "version": "1.0",
        "paths": {
            "authoritative_source_root": str(sources.resolve()),
            "generator_runtime_root": str(generator.resolve()),
            "profile_staging_root": str(profile_staging.resolve()),
            "product_registry_file": str(registry.resolve()),
            "profiles_root": str(profiles.resolve()),
            "repository_root": str(repository.resolve()),
            "upload_catalog_directory": str(uploads.resolve()),
            "wb_export_file": str(wb_export.resolve()),
        },
        "expected_sha256": {
            "product_registry_file": hashlib.sha256(registry.read_bytes()).hexdigest(),
        },
    }
    locator_path = write_json(base / "source_locator.local.json", payload)
    selection = binding_runtime.LocatorSelection(locator_path.resolve(), "cli")
    return payload, locator_path, binding_runtime.load_locators(selection)


def make_locator_tree_v2(root: Path, name: str = "local-v2"):
    payload, locator_path, _ = make_locator_tree(root, name)
    source_root = Path(payload["paths"]["authoritative_source_root"])
    wb_directory = source_root / "registered-wb-exports"
    wb_directory.mkdir()
    payload["version"] = "2.0"
    payload["paths"].pop("wb_export_file")
    payload["paths"]["wb_export_directory"] = str(wb_directory.resolve())
    write_json(locator_path, payload)
    selection = binding_runtime.LocatorSelection(locator_path.resolve(), "cli")
    return payload, locator_path, binding_runtime.load_locators(selection)


def synthetic_matrix(profile_ids=("SYNTH-PROFILE-A",), artwork_ids=(900001,)) -> dict:
    artworks = []
    sizes = ((10, 20), (20, 30), (30, 40), (40, 50), (50, 60), (60, 70))
    for profile_id, artwork_id in zip(profile_ids, artwork_ids):
        records = []
        for index, (width, height) in enumerate(sizes):
            article = f"SYNTH {artwork_id} {width}\u0445{height}"
            assigned = index == 0
            records.append(
                {
                    "size_cm": f"{width}\u0445{height}",
                    "seller_article": article,
                    "source_file": "upload.xlsx",
                    "wb_article": "SYNTH-WB" if assigned else None,
                    "barcode": "SYNTH-BARCODE" if assigned else None,
                    "wb_status": (
                        "ASSIGNED_EXACT_MATCH" if assigned else "WB_NOT_ASSIGNED_YET"
                    ),
                }
            )
        artworks.append(
            {
                "artwork_id": artwork_id,
                "group_profile_id": profile_id,
                "seller_type": "SYNTH",
                "confirmed_formats": ["VERTICAL"],
                "format_count": 1,
                "media_master_assets": 16,
                "size_records": records,
            }
        )
    return {
        "version": "1.0",
        "status": "SYNTHETIC_TEST_ONLY",
        "sources": {
            "planned_upload_catalog_directory": "LEGACY_PATH_MUST_NOT_BE_USED",
            "wb_export": "LEGACY_PATH_MUST_NOT_BE_USED",
        },
        "artworks": artworks,
    }


def scanned_records_from_matrix(matrix: dict, source_role: str, source_file: str):
    target_ids = {int(item["artwork_id"]) for item in matrix["artworks"]}
    records = []
    for artwork in matrix["artworks"]:
        for index, item in enumerate(artwork["size_records"]):
            parsed = applier._parse_article(item["seller_article"], target_ids)
            if parsed is None:
                raise AssertionError("synthetic article did not parse")
            parsed.update(
                {
                    "source_role": source_role,
                    "source_file": source_file,
                    "source_sheet": "synthetic",
                    "source_row": index + 2,
                    "wb_article": item["wb_article"],
                    "barcode": item["barcode"],
                }
            )
            records.append(parsed)
    return records


def create_profile_workspaces(locators, matrix: dict) -> None:
    for artwork in matrix["artworks"]:
        profile_id = artwork["group_profile_id"]
        workspace = locators.profiles_root / profile_id
        workspace.mkdir(parents=True, exist_ok=True)
        article = artwork["size_records"][0]["seller_article"]
        project = {
            "repository_root": "legacy-local-value",
            "product_registry": "legacy-local-value",
            "size_variant_sources": [],
        }
        product_data = {
            "artworks": {
                str(artwork["artwork_id"]): {
                    "seller_article": article,
                    "size_variants": [
                        {
                            "seller_article": article,
                            "sku_id": f"SYNTH-SKU-{artwork['artwork_id']}",
                            "variant_code": f"SYNTH-VARIANT-{artwork['artwork_id']}",
                        }
                    ],
                    "registry_sync": {"sku_verified": True},
                }
            }
        }
        write_json(workspace / "project.json", project)
        write_json(workspace / "product_data.json", product_data)
        (workspace / "run_profile_preview.py").write_text(
            "# synthetic old runner\n", encoding="utf-8"
        )


def tree_snapshot(root: Path):
    return {
        path.relative_to(root).as_posix(): (path.read_bytes(), path.stat().st_mtime_ns)
        for path in sorted(root.rglob("*"))
        if path.is_file()
    }


class LocatorContractTests(unittest.TestCase):
    def test_v2_locator_selects_one_registered_wb_directory(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            payload, _, locators = make_locator_tree_v2(Path(raw))
        self.assertEqual(locators.locator_version, "2.0")
        self.assertIsNone(locators.wb_export_file)
        self.assertEqual(
            locators.wb_export_directory,
            Path(payload["paths"]["wb_export_directory"]),
        )

    def test_cli_precedes_named_environment_and_environment_is_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, cli_path, _ = make_locator_tree(root, "cli")
            _, env_path, _ = make_locator_tree(root, "env")
            with patch.dict(
                os.environ,
                {binding_runtime.LOCATOR_ENV: str(env_path)},
                clear=False,
            ):
                selected = binding_runtime.select_locator_path(cli_path)
                self.assertEqual(selected.source, "cli")
                self.assertEqual(selected.path, cli_path.resolve())
                selected = binding_runtime.select_locator_path(None)
                self.assertEqual(selected.source, "environment")
                self.assertEqual(selected.path, env_path.resolve())

    def test_locator_requires_named_cli_or_environment_path(self) -> None:
        with patch.dict(os.environ, {}, clear=True):
            with self.assertRaises(binding_runtime.LocatorError) as caught:
                binding_runtime.select_locator_path(None)
        self.assertEqual(caught.exception.code, "LOCATOR_NOT_SELECTED")

    def test_example_is_placeholder_only_and_cannot_be_loaded(self) -> None:
        payload = json.loads(EXAMPLE_LOCATOR.read_text(encoding="utf-8"))
        self.assertTrue(all(value.startswith("<") for value in payload["paths"].values()))
        self.assertTrue(
            all(value.startswith("<") for value in payload["expected_sha256"].values())
        )
        selection = binding_runtime.LocatorSelection(EXAMPLE_LOCATOR.resolve(), "cli")
        with self.assertRaises(binding_runtime.LocatorError) as caught:
            binding_runtime.load_locators(selection)
        self.assertEqual(caught.exception.code, "LOCATOR_PLACEHOLDER_ACTIVE")

    def test_missing_and_malformed_locator_errors_are_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            sentinel = "DO_NOT_ECHO_LOCAL_PATH_OR_VALUE"
            root = Path(raw) / sentinel
            root.mkdir()
            missing = root / "missing.json"
            with self.assertRaises(binding_runtime.LocatorError) as caught:
                binding_runtime.select_locator_path(missing)
            self.assertNotIn(sentinel, str(caught.exception))
            malformed = root / "malformed.json"
            malformed.write_text('{"private":"' + sentinel + '",}', encoding="utf-8")
            selection = binding_runtime.LocatorSelection(malformed.resolve(), "cli")
            with self.assertRaises(binding_runtime.LocatorError) as caught:
                binding_runtime.load_locators(selection)
            self.assertNotIn(sentinel, str(caught.exception))
            self.assertNotIn(str(root), str(caught.exception))

            invalid_encoding = root / binding_runtime.LOCAL_LOCATOR_FILENAME
            invalid_encoding.write_bytes(b"\xff\xfe\x00PRIVATE_VALUE")
            selection = binding_runtime.LocatorSelection(
                invalid_encoding.resolve(), "cli"
            )
            with self.assertRaises(binding_runtime.LocatorError) as caught:
                binding_runtime.load_locators(selection)
            self.assertEqual(caught.exception.code, "LOCATOR_ENCODING_INVALID")
            self.assertNotIn(sentinel, str(caught.exception))
            self.assertNotIn(str(root), str(caught.exception))

    def test_schema_rejects_missing_fields_and_matrix_facts(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            payload, locator_path, _ = make_locator_tree(root)
            missing = copy.deepcopy(payload)
            missing["paths"].pop("wb_export_file")
            write_json(locator_path, missing)
            with self.assertRaises(binding_runtime.LocatorError):
                binding_runtime.load_locators(
                    binding_runtime.LocatorSelection(locator_path.resolve(), "cli")
                )
            forbidden = copy.deepcopy(payload)
            forbidden["artworks"] = []
            write_json(locator_path, forbidden)
            with self.assertRaises(binding_runtime.LocatorError) as caught:
                binding_runtime.load_locators(
                    binding_runtime.LocatorSelection(locator_path.resolve(), "cli")
                )
            self.assertEqual(caught.exception.code, "LOCATOR_SCHEMA_INVALID")

    def test_duplicate_locator_json_key_is_rejected_without_echoing_value(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            sentinel = "DO_NOT_ECHO_DUPLICATE_VALUE"
            path = Path(raw) / "source_locator.local.json"
            path.write_text(
                '{"version":"1.0","version":"' + sentinel + '"}',
                encoding="utf-8",
            )
            with self.assertRaises(binding_runtime.LocatorError) as caught:
                binding_runtime.load_locators(
                    binding_runtime.LocatorSelection(path.resolve(), "cli")
                )
            self.assertEqual(caught.exception.code, "LOCATOR_JSON_DUPLICATE_KEY")
            self.assertNotIn(sentinel, str(caught.exception))

    def test_containment_and_registry_hash_are_fail_closed(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            payload, locator_path, _ = make_locator_tree(root)
            outside = root / "outside"
            outside.mkdir()
            payload["paths"]["upload_catalog_directory"] = str(outside.resolve())
            write_json(locator_path, payload)
            with self.assertRaises(binding_runtime.LocatorError) as caught:
                binding_runtime.load_locators(
                    binding_runtime.LocatorSelection(locator_path.resolve(), "cli")
                )
            self.assertEqual(caught.exception.code, "LOCATOR_CONTAINMENT_FAILED")
            payload, locator_path, _ = make_locator_tree(root, "hash")
            payload["expected_sha256"]["product_registry_file"] = "0" * 64
            write_json(locator_path, payload)
            with self.assertRaises(binding_runtime.LocatorError) as caught:
                binding_runtime.load_locators(
                    binding_runtime.LocatorSelection(locator_path.resolve(), "cli")
                )
            self.assertEqual(caught.exception.code, "LOCATOR_REGISTRY_HASH_MISMATCH")

    def test_profiles_root_inside_tracked_repository_is_forbidden(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            payload, locator_path, _ = make_locator_tree(root)
            repository = Path(payload["paths"]["repository_root"])
            staging = repository / "profile-staging"
            profiles = staging / "generator_profiles"
            profiles.mkdir(parents=True)
            payload["paths"]["profile_staging_root"] = str(staging.resolve())
            payload["paths"]["profiles_root"] = str(profiles.resolve())
            write_json(locator_path, payload)
            with self.assertRaises(binding_runtime.LocatorError) as caught:
                binding_runtime.load_locators(
                    binding_runtime.LocatorSelection(locator_path.resolve(), "cli")
                )
            self.assertEqual(
                caught.exception.code, "PROFILE_STAGING_REPOSITORY_OVERLAP"
            )

    def test_profile_staging_cannot_overlap_sources_or_filesystem_root(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            payload, locator_path, _ = make_locator_tree(root)
            source_root = Path(payload["paths"]["authoritative_source_root"])
            staging = source_root / "profile-staging"
            profiles = staging / "generator_profiles"
            profiles.mkdir(parents=True)
            (staging / binding_runtime.PROFILE_STAGING_MARKER).write_bytes(
                binding_runtime.PROFILE_STAGING_MARKER_BYTES
            )
            payload["paths"]["profile_staging_root"] = str(staging.resolve())
            payload["paths"]["profiles_root"] = str(profiles.resolve())
            write_json(locator_path, payload)
            with self.assertRaises(binding_runtime.LocatorError) as caught:
                binding_runtime.load_locators(
                    binding_runtime.LocatorSelection(locator_path.resolve(), "cli")
                )
            self.assertEqual(caught.exception.code, "PROFILE_STAGING_SOURCE_OVERLAP")

            payload, locator_path, _ = make_locator_tree(root, "reverse-overlap")
            staging = Path(payload["paths"]["profile_staging_root"])
            nested_source = staging / "nested-source"
            nested_uploads = nested_source / "uploads"
            nested_uploads.mkdir(parents=True)
            nested_wb = nested_source / "wb-export.xlsx"
            nested_wb.write_bytes(b"synthetic-wb")
            (nested_uploads / "upload.xlsx").write_bytes(b"synthetic-upload")
            payload["paths"]["authoritative_source_root"] = str(nested_source.resolve())
            payload["paths"]["upload_catalog_directory"] = str(nested_uploads.resolve())
            payload["paths"]["wb_export_file"] = str(nested_wb.resolve())
            write_json(locator_path, payload)
            with self.assertRaises(binding_runtime.LocatorError) as caught:
                binding_runtime.load_locators(
                    binding_runtime.LocatorSelection(locator_path.resolve(), "cli")
                )
            self.assertEqual(caught.exception.code, "PROFILE_STAGING_SOURCE_OVERLAP")

            payload, locator_path, _ = make_locator_tree(root, "filesystem-root")
            payload["paths"]["profile_staging_root"] = str(
                Path(root.anchor).resolve()
            )
            write_json(locator_path, payload)
            with self.assertRaises(binding_runtime.LocatorError) as caught:
                binding_runtime.load_locators(
                    binding_runtime.LocatorSelection(locator_path.resolve(), "cli")
                )
            self.assertEqual(caught.exception.code, "PROFILE_STAGING_ROOT_TOO_BROAD")

    def test_applier_import_and_synthetic_tests_do_not_require_openpyxl(self) -> None:
        spec = importlib.util.spec_from_file_location("applier_without_openpyxl", APPLIER_PATH)
        self.assertIsNotNone(spec)
        self.assertIsNotNone(spec.loader)
        module = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, {"openpyxl": None}):
            spec.loader.exec_module(module)
            with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                module._scan_workbook(Path("SYNTHETIC_NOT_READ"), {1}, "SYNTHETIC")
        self.assertEqual(caught.exception.code, "WORKBOOK_READER_UNAVAILABLE")
        self.assertNotIn("SYNTHETIC_NOT_READ", str(caught.exception))


class MatrixAuthorityTests(unittest.TestCase):
    def test_arbitrary_matrix_path_and_unreviewed_content_are_blocked_before_scan(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locators = make_locator_tree(root)
            alternate = write_json(root / "alternate.json", synthetic_matrix())
            scanner = Mock(side_effect=AssertionError("scanner must not run"))
            with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                applier._read_authoritative_sources(
                    alternate,
                    locators,
                    scanner=scanner,
                )
            self.assertEqual(caught.exception.code, "MATRIX_PATH_NOT_CANONICAL")
            scanner.assert_not_called()

            pinned = write_json(root / applier.ACCEPTED_MATRIX_FILENAME, synthetic_matrix())
            with patch.object(applier, "ACCEPTED_MATRIX_PATH", pinned), patch.object(
                applier, "ACCEPTED_MATRIX_SHA256", "0" * 64
            ):
                with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                    applier._read_authoritative_sources(
                        pinned,
                        locators,
                        scanner=scanner,
                    )
            self.assertEqual(caught.exception.code, "MATRIX_HASH_MISMATCH")
            scanner.assert_not_called()

            unaccepted = synthetic_matrix()
            unaccepted.update(
                {
                    "document_type": applier.ACCEPTED_MATRIX_CONTRACT["document_type"],
                    "status": "UNREVIEWED",
                    "version": applier.ACCEPTED_MATRIX_CONTRACT["version"],
                }
            )
            write_json(pinned, unaccepted)
            pinned_hash = hashlib.sha256(pinned.read_bytes()).hexdigest()
            with patch.object(applier, "ACCEPTED_MATRIX_PATH", pinned), patch.object(
                applier, "ACCEPTED_MATRIX_SHA256", pinned_hash
            ):
                with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                    applier._read_authoritative_sources(
                        pinned,
                        locators,
                        scanner=scanner,
                    )
            self.assertEqual(caught.exception.code, "MATRIX_CONTRACT_MISMATCH")
            scanner.assert_not_called()

    def test_matrix_materialization_is_exact_and_does_not_mutate_facts(self) -> None:
        matrix = synthetic_matrix()
        before = copy.deepcopy(matrix)
        upload_records, wb_by_article = applier._matrix_authoritative_records(matrix)
        self.assertEqual(matrix, before)
        self.assertEqual(len(upload_records), 6)
        self.assertEqual(len(wb_by_article), 1)
        expected = matrix["artworks"][0]["size_records"][0]["seller_article"]
        self.assertEqual(upload_records[0]["seller_article"], expected)

    def test_unverified_matrix_cannot_claim_or_merge_accepted_wb_provenance(
        self,
    ) -> None:
        matrix = synthetic_matrix()
        _, unverified_wb = applier._matrix_authoritative_records(
            matrix,
            accepted_matrix_provenance=False,
        )
        self.assertEqual(
            next(iter(unverified_wb.values()))["source_role"],
            "UNVERIFIED_MATRIX_WB_FACT",
        )
        with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
            applier._merge_registered_wb_records(
                unverified_wb,
                [],
                set(unverified_wb),
            )
        self.assertEqual(caught.exception.code, "WB_BASELINE_PROVENANCE_INVALID")

    def test_v2_extension_rejects_unverified_matrix_before_workbook_scan(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locators = make_locator_tree_v2(root)
            matrix = synthetic_matrix()
            for record in matrix["artworks"][0]["size_records"]:
                record["wb_article"] = None
                record["barcode"] = None
                record["wb_status"] = "WB_NOT_ASSIGNED_YET"
            matrix_path = write_json(root / "unverified-matrix.json", matrix)
            scanner = Mock(side_effect=AssertionError("scanner must not run"))
            with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                applier._read_authoritative_sources(
                    matrix_path,
                    locators,
                    scanner=scanner,
                    enforce_accepted_matrix=False,
                )
            self.assertEqual(
                caught.exception.code,
                "WB_EXTENSION_REQUIRES_ACCEPTED_MATRIX",
            )
            scanner.assert_not_called()

    def test_assigned_matrix_wb_identity_requires_barcode(self) -> None:
        matrix = synthetic_matrix()
        matrix["artworks"][0]["size_records"][0]["barcode"] = None
        with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
            applier._matrix_authoritative_records(matrix)
        self.assertEqual(caught.exception.code, "MATRIX_WB_ASSIGNMENT_INVALID")

    def test_filesystem_sources_validate_matrix_but_cannot_rewrite_it(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locators = make_locator_tree(root)
            matrix = synthetic_matrix()
            matrix_path = write_json(root / "matrix.json", matrix)
            before = matrix_path.read_bytes()

            def scanner(path, target_ids, source_role):
                self.assertEqual(target_ids, {900001})
                return scanned_records_from_matrix(matrix, source_role, path.name)

            loaded, upload_records, wb_by_article = applier._read_authoritative_sources(
                matrix_path,
                locators,
                scanner=scanner,
                enforce_accepted_matrix=False,
            )
            self.assertEqual(matrix_path.read_bytes(), before)
            self.assertEqual(loaded, matrix)
            self.assertEqual(len(upload_records), 6)
            self.assertEqual(len(wb_by_article), 1)

    def test_source_difference_blocks_instead_of_rewriting_matrix(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locators = make_locator_tree(root)
            matrix = synthetic_matrix()
            matrix_path = write_json(root / "matrix.json", matrix)
            before = matrix_path.read_bytes()

            def scanner(path, target_ids, source_role):
                rows = scanned_records_from_matrix(matrix, source_role, path.name)
                if source_role == "PRODUCT_UPLOAD_EXCEL":
                    rows[0]["seller_article"] = rows[0]["seller_article"].replace(
                        "\u0445", "x"
                    )
                return rows

            with self.assertRaises(binding_runtime.BindingSafetyError):
                applier._read_authoritative_sources(
                    matrix_path,
                    locators,
                    scanner=scanner,
                    enforce_accepted_matrix=False,
                )
            self.assertEqual(matrix_path.read_bytes(), before)

    def test_extra_upload_or_wb_identity_for_selected_artwork_blocks(self) -> None:
        for extra_role in ("PRODUCT_UPLOAD_EXCEL", "WB_CABINET_EXPORT"):
            with self.subTest(extra_role=extra_role), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                _, _, locators = make_locator_tree(root)
                matrix = synthetic_matrix()
                matrix_path = write_json(root / "matrix.json", matrix)

                def scanner(path, target_ids, source_role):
                    rows = scanned_records_from_matrix(matrix, source_role, path.name)
                    if source_role == extra_role:
                        extra = applier._parse_article(
                            "SYNTH 900001 70\u044580", target_ids
                        )
                        if extra is None:
                            raise AssertionError("synthetic extra article did not parse")
                        extra.update(
                            {
                                "source_file": path.name,
                                "wb_article": "SYNTH-EXTRA-WB",
                                "barcode": "SYNTH-EXTRA-BARCODE",
                            }
                        )
                        rows.append(extra)
                    return rows

                with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                    applier._read_authoritative_sources(
                        matrix_path,
                        locators,
                        scanner=scanner,
                        enforce_accepted_matrix=False,
                    )
                expected_code = (
                    "UPLOAD_SOURCE_MATRIX_SET_MISMATCH"
                    if extra_role == "PRODUCT_UPLOAD_EXCEL"
                    else "WB_SOURCE_MATRIX_SET_MISMATCH"
                )
                self.assertEqual(caught.exception.code, expected_code)

    def test_identical_duplicate_exact_source_rows_are_rejected(self) -> None:
        for duplicate_role in ("PRODUCT_UPLOAD_EXCEL", "WB_CABINET_EXPORT"):
            with self.subTest(role=duplicate_role), tempfile.TemporaryDirectory() as raw:
                root = Path(raw)
                _, _, locators = make_locator_tree(root)
                matrix = synthetic_matrix()
                matrix_path = write_json(root / "matrix.json", matrix)

                def scanner(path, target_ids, source_role):
                    rows = scanned_records_from_matrix(matrix, source_role, path.name)
                    if source_role == duplicate_role:
                        duplicate_index = (
                            0 if duplicate_role == "PRODUCT_UPLOAD_EXCEL" else 1
                        )
                        rows.append(copy.deepcopy(rows[duplicate_index]))
                    return rows

                with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                    applier._read_authoritative_sources(
                        matrix_path,
                        locators,
                        scanner=scanner,
                        enforce_accepted_matrix=False,
                    )
                expected_code = (
                    "UPLOAD_SOURCE_DUPLICATE"
                    if duplicate_role == "PRODUCT_UPLOAD_EXCEL"
                    else "WB_SOURCE_DUPLICATE"
                )
                self.assertEqual(caught.exception.code, expected_code)


class AllProfilePlannerTests(unittest.TestCase):
    def build_fixture(self, root: Path):
        _, _, locators = make_locator_tree(root)
        matrix = synthetic_matrix(
            profile_ids=("SYNTH-PROFILE-A", "SYNTH-PROFILE-B"),
            artwork_ids=(900001, 900002),
        )
        upload_records, wb_by_article = applier._matrix_authoritative_records(matrix)
        bindings = applier._build_bindings(matrix, upload_records, wb_by_article)
        create_profile_workspaces(locators, matrix)
        return locators, matrix, bindings

    def test_plan_rejects_registry_sku_reuse_across_artworks(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            locators, matrix, bindings = self.build_fixture(Path(raw))
            first, second = matrix["artworks"]
            first_path = (
                locators.profiles_root
                / first["group_profile_id"]
                / "product_data.json"
            )
            second_path = (
                locators.profiles_root
                / second["group_profile_id"]
                / "product_data.json"
            )
            first_payload = json.loads(first_path.read_text(encoding="utf-8"))
            second_payload = json.loads(second_path.read_text(encoding="utf-8"))
            reused_sku = first_payload["artworks"][str(first["artwork_id"])][
                "size_variants"
            ][0]["sku_id"]
            second_payload["artworks"][str(second["artwork_id"])][
                "size_variants"
            ][0]["sku_id"] = reused_sku
            write_json(second_path, second_payload)
            before = tree_snapshot(locators.profiles_root)
            with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                applier._plan_all_profile_changes(
                    locators,
                    bindings,
                    validate_only=True,
                )
            self.assertEqual(caught.exception.code, "PROFILE_REGISTRY_SKU_DUPLICATE")
            self.assertEqual(tree_snapshot(locators.profiles_root), before)

    def test_v2_six_workbook_end_to_end_preserves_union_registry_and_provenance(
        self,
    ) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            locator_payload, _, locators = make_locator_tree_v2(root)
            self.assertEqual(locator_payload["version"], "2.0")
            self.assertIsNotNone(locators.wb_export_directory)

            profile_ids = tuple(
                f"SYNTH-PROFILE-{artwork_index // 5 + 1}"
                for artwork_index in range(15)
            )
            artwork_ids = tuple(range(900001, 900016))
            matrix = synthetic_matrix(profile_ids=profile_ids, artwork_ids=artwork_ids)
            matrix.update(applier.ACCEPTED_MATRIX_CONTRACT)
            matrix_records = [
                record
                for artwork in matrix["artworks"]
                for record in artwork["size_records"]
            ]
            for record in matrix_records:
                record["wb_article"] = None
                record["barcode"] = None
                record["wb_status"] = "WB_NOT_ASSIGNED_YET"
            for index, record in enumerate(matrix_records[:14], start=1):
                record["wb_article"] = f"BASE-WB-{index:03d}"
                record["barcode"] = f"BASE-BARCODE-{index:03d}"
                record["wb_status"] = "ASSIGNED_EXACT_MATCH"

            matrix_path = write_json(root / applier.ACCEPTED_MATRIX_FILENAME, matrix)
            matrix_bytes = matrix_path.read_bytes()
            matrix_sha256 = hashlib.sha256(matrix_bytes).hexdigest()

            repeated_baseline = matrix_records[:5]
            new_registered = matrix_records[14:31]
            registered_rows = []
            for record in repeated_baseline:
                registered_rows.append(
                    {
                        "seller_article": record["seller_article"],
                        "wb_article": record["wb_article"],
                        "barcode": record["barcode"],
                    }
                )
            for index, record in enumerate(new_registered, start=15):
                registered_rows.append(
                    {
                        "seller_article": record["seller_article"],
                        "wb_article": f"REGISTERED-WB-{index:03d}",
                        "barcode": f"REGISTERED-BARCODE-{index:03d}",
                    }
                )

            wb_directory = locators.wb_export_directory
            self.assertIsNotNone(wb_directory)
            records_by_file: dict[str, list[dict]] = {}
            source_files = []
            original_workbook_bytes: dict[str, bytes] = {}
            for part in range(1, 7):
                workbook = wb_directory / f"synthetic-part-{part}.xlsx"
                content = f"SYNTHETIC-XLSX-PART-{part}".encode("ascii")
                workbook.write_bytes(content)
                original_workbook_bytes[workbook.name] = content
                records_by_file[workbook.name] = []
                source_files.append(
                    {
                        "name": workbook.name,
                        "bytes": len(content),
                        "sha256": hashlib.sha256(content).hexdigest(),
                        "record_count": 0,
                    }
                )
            for index, row in enumerate(registered_rows):
                filename = source_files[index % 6]["name"]
                records_by_file[filename].append(
                    {
                        **row,
                        "source_role": "WB_CABINET_EXPORT",
                        "source_file": filename,
                        "source_sheet": "synthetic",
                        "source_row": index + 5,
                    }
                )
            for item in source_files:
                item["record_count"] = len(records_by_file[item["name"]])

            base_index_path = root / applier.REGISTERED_SOURCE_BASE_INDEX_FILENAME
            base_index_path.write_bytes(b'{"schema":"synthetic-v1"}')
            base_index_sha256 = hashlib.sha256(base_index_path.read_bytes()).hexdigest()
            extension_contract = {
                "extends_index": (
                    f"pipeline/{applier.REGISTERED_SOURCE_BASE_INDEX_FILENAME}"
                ),
                "extended_index_sha256": base_index_sha256,
                "base_index_preserved_unchanged": True,
                "base_sections_remain_authoritative_in_v1": [
                    "planned_upload_catalogs",
                    "full_photobank_freeze_audit",
                    "working_group_documents",
                ],
            }
            source_index_payload = {
                **applier.REGISTERED_SOURCE_INDEX_CONTRACT,
                "extension": extension_contract,
                "wb_store_exports": {
                    "file_count": 6,
                    "file_set_closed": True,
                    "record_count": len(registered_rows),
                    "sheet": applier.PRODUCT_SHEET_NAME,
                    "header_row": applier.WORKBOOK_HEADER_ROW,
                    "instruction_row": applier.WORKBOOK_INSTRUCTION_ROW,
                    "first_data_row": applier.WORKBOOK_FIRST_DATA_ROW,
                    "openpyxl_read_contract": (
                        "FULL_WORKBOOK_MODE_REQUIRED_STALE_DIMENSIONS_MUST_NOT_TRUNCATE_ROWS"
                    ),
                    "files": source_files,
                },
            }
            source_index_path = write_json(
                root / applier.REGISTERED_SOURCE_INDEX_FILENAME,
                source_index_payload,
            )
            source_index_sha256 = hashlib.sha256(
                source_index_path.read_bytes()
            ).hexdigest()

            upload_rows = scanned_records_from_matrix(
                matrix,
                "PRODUCT_UPLOAD_EXCEL",
                "upload.xlsx",
            )
            upload_file = locators.upload_catalog_directory / "upload.xlsx"
            root_index_payload = {
                "planned_upload_catalogs": {
                    "file_count": 1,
                    "seller_article_rows": len(upload_rows),
                    "files": [
                        {
                            "name": upload_file.name,
                            "bytes": upload_file.stat().st_size,
                            "sha256": hashlib.sha256(
                                upload_file.read_bytes()
                            ).hexdigest(),
                            "seller_article_rows": len(upload_rows),
                        }
                    ],
                }
            }
            scanned_wb_names = []

            def scanner(source, target_ids, source_role):
                self.assertIsNone(target_ids)
                self.assertIsInstance(source, applier.ImmutableWorkbookSource)
                if source_role == "PRODUCT_UPLOAD_EXCEL":
                    self.assertEqual(source.name, upload_file.name)
                    self.assertEqual(source.content, upload_file.read_bytes())
                    return copy.deepcopy(upload_rows)
                scanned_wb_names.append(source.name)
                self.assertEqual(source.content, original_workbook_bytes[source.name])
                return copy.deepcopy(records_by_file[source.name])

            with patch.multiple(
                applier,
                ACCEPTED_MATRIX_PATH=matrix_path.resolve(),
                ACCEPTED_MATRIX_SHA256=matrix_sha256,
                REGISTERED_SOURCE_INDEX_PATH=source_index_path.resolve(),
                REGISTERED_SOURCE_INDEX_SHA256=source_index_sha256,
                REGISTERED_SOURCE_BASE_INDEX_PATH=base_index_path.resolve(),
                REGISTERED_SOURCE_BASE_INDEX_SHA256=base_index_sha256,
                REGISTERED_SOURCE_EXTENSION_CONTRACT=extension_contract,
                _load_registered_source_chain=Mock(
                    return_value=(
                        source_index_payload,
                        {},
                        root_index_payload,
                    )
                ),
                _load_registered_source_index=Mock(
                    return_value=source_index_payload
                ),
            ):
                loaded, upload_records, wb_by_article = (
                    applier._read_authoritative_sources(
                        matrix_path,
                        locators,
                        scanner=scanner,
                    )
                )
                self.assertEqual(matrix_path.read_bytes(), matrix_bytes)
                self.assertEqual(loaded, matrix)
                self.assertEqual(len(upload_records), 90)
                self.assertEqual(len(wb_by_article), 31)
                self.assertEqual(
                    sorted(scanned_wb_names),
                    sorted(item["name"] for item in source_files),
                )

                baseline_records = [
                    item
                    for item in wb_by_article.values()
                    if item["source_role"] == "ACCEPTED_MATRIX_WB_FACT"
                ]
                registered_records = [
                    item
                    for item in wb_by_article.values()
                    if item["source_role"] == applier.REGISTERED_WB_SOURCE_ROLE
                ]
                self.assertEqual(len(baseline_records), 14)
                self.assertEqual(len(registered_records), 17)
                for flat_index, record in enumerate(matrix_records[:14]):
                    preserved = wb_by_article[record["seller_article"]]
                    self.assertEqual(
                        {
                            "wb_article": preserved["wb_article"],
                            "barcode": preserved["barcode"],
                            "source_role": preserved["source_role"],
                            "source_locator": preserved["source_locator"],
                            "source_file": preserved["source_file"],
                            "source_sha256": preserved["source_sha256"],
                            "matrix_artwork_index": preserved[
                                "matrix_artwork_index"
                            ],
                            "matrix_record_index": preserved["matrix_record_index"],
                        },
                        {
                            "wb_article": record["wb_article"],
                            "barcode": record["barcode"],
                            "source_role": "ACCEPTED_MATRIX_WB_FACT",
                            "source_locator": "accepted_matrix",
                            "source_file": matrix_path.name,
                            "source_sha256": matrix_sha256,
                            "matrix_artwork_index": flat_index // 6,
                            "matrix_record_index": flat_index % 6,
                        },
                    )

                bindings = applier._build_bindings(
                    loaded,
                    upload_records,
                    wb_by_article,
                )
                variants = [
                    variant
                    for binding in bindings.values()
                    for variant in binding["variants"]
                ]
                self.assertEqual(len(bindings), 15)
                self.assertEqual(len(variants), 90)
                self.assertEqual(sum(bool(item["wb_article"]) for item in variants), 31)
                self.assertEqual(sum(not item["wb_article"] for item in variants), 59)

                for variant in variants:
                    wb_sources = [
                        item
                        for item in variant["source_records"]
                        if item["source_role"]
                        in {"ACCEPTED_MATRIX_WB_FACT", applier.REGISTERED_WB_SOURCE_ROLE}
                    ]
                    if not variant["wb_article"]:
                        self.assertEqual(wb_sources, [])
                        continue
                    self.assertEqual(len(wb_sources), 1)
                    provenance = wb_sources[0]
                    self.assertNotEqual(
                        provenance.get("source_locator"),
                        "wb_export_file",
                    )
                    if provenance["source_role"] == "ACCEPTED_MATRIX_WB_FACT":
                        self.assertEqual(provenance["source_locator"], "accepted_matrix")
                        self.assertEqual(provenance["source_file"], matrix_path.name)
                        self.assertEqual(provenance["source_sha256"], matrix_sha256)
                        source_record = loaded["artworks"][
                            provenance["matrix_artwork_index"]
                        ]["size_records"][provenance["matrix_record_index"]]
                        self.assertEqual(
                            source_record["seller_article"],
                            variant["seller_article"],
                        )
                    else:
                        self.assertEqual(
                            provenance["source_locator"],
                            "wb_export_directory",
                        )
                        self.assertEqual(
                            provenance["source_index_sha256"],
                            source_index_sha256,
                        )
                        self.assertTrue(
                            (wb_directory / provenance["source_file"]).is_file()
                        )
                        source_row = next(
                            row
                            for row in records_by_file[provenance["source_file"]]
                            if row["source_sheet"] == provenance["source_sheet"]
                            and row["source_row"] == provenance["source_row"]
                        )
                        self.assertEqual(
                            (
                                source_row["seller_article"],
                                source_row["wb_article"],
                                source_row["barcode"],
                            ),
                            (
                                variant["seller_article"],
                                variant["wb_article"],
                                variant["barcode"],
                            ),
                        )

                products_by_profile: dict[str, dict[str, dict]] = {}
                registry_pairs: dict[str, tuple[str, str]] = {}
                product_registry_pairs: dict[str, tuple[str, str]] = {}
                for artwork in matrix["artworks"]:
                    profile_id = artwork["group_profile_id"]
                    product_variants = []
                    for record in artwork["size_records"]:
                        article = record["seller_article"]
                        sku_id = f"SKU-{len(registry_pairs) + 1:06d}"
                        variant_code = f"VAR-{len(registry_pairs) + 1:06d}"
                        registry_pairs[article] = (sku_id, variant_code)
                        product_variants.append(
                            {
                                "seller_article": article,
                                "sku_id": sku_id,
                                "variant_code": variant_code,
                            }
                        )
                    artwork_key = str(artwork["artwork_id"])
                    product_id = f"PROD-{artwork['artwork_id']}"
                    passport_id = f"PASS-{artwork['artwork_id']}"
                    product_registry_pairs[artwork_key] = (product_id, passport_id)
                    products_by_profile.setdefault(profile_id, {})[artwork_key] = {
                        "product_id": product_id,
                        "passport_id": passport_id,
                        "seller_article": artwork["size_records"][0]["seller_article"],
                        "size_variants": product_variants,
                        "registry_sync": {"sku_verified": True},
                    }
                for profile_id, products in products_by_profile.items():
                    workspace = locators.profiles_root / profile_id
                    workspace.mkdir(parents=True, exist_ok=True)
                    write_json(
                        workspace / "project.json",
                        {
                            "repository_root": "legacy-local-value",
                            "product_registry": "legacy-local-value",
                            "size_variant_sources": [],
                        },
                    )
                    write_json(workspace / "product_data.json", {"artworks": products})
                    (workspace / "run_profile_preview.py").write_text(
                        "# synthetic old runner\n",
                        encoding="utf-8",
                    )

                before = tree_snapshot(locators.profiles_root)
                plan = applier._plan_all_profile_changes(
                    locators,
                    bindings,
                    validate_only=True,
                )
                self.assertEqual(tree_snapshot(locators.profiles_root), before)
                self.assertEqual(
                    plan.summary,
                    {
                        **plan.summary,
                        "profile_count": 3,
                        "artwork_count": 15,
                        "size_variant_count": 90,
                        "wb_assigned_count": 31,
                        "wb_not_assigned_count": 59,
                        "planned_write_count": 12,
                        "writes_performed": False,
                    },
                )
                planned_variants = []
                for planned in plan.writes:
                    if planned.target.name != "product_data.json":
                        continue
                    payload = json.loads(planned.content.decode("utf-8"))
                    for artwork_key, product in payload["artworks"].items():
                        self.assertEqual(
                            (product["product_id"], product["passport_id"]),
                            product_registry_pairs[artwork_key],
                        )
                        planned_variants.extend(product["size_variants"])
                self.assertEqual(len(planned_variants), 90)
                for variant in planned_variants:
                    expected_sku, expected_variant = registry_pairs[
                        variant["seller_article"]
                    ]
                    self.assertEqual(variant["sku_id"], expected_sku)
                    self.assertEqual(variant["variant_code"], expected_variant)
                no_wb_variants = [
                    item for item in planned_variants if item["wb_article"] is None
                ]
                self.assertEqual(len(no_wb_variants), 59)
                for no_wb_variant in no_wb_variants:
                    self.assertIsNone(no_wb_variant["barcode"])
                    expected_sku, expected_variant = registry_pairs[
                        no_wb_variant["seller_article"]
                    ]
                    self.assertEqual(no_wb_variant["sku_id"], expected_sku)
                    self.assertEqual(
                        no_wb_variant["variant_code"],
                        expected_variant,
                    )

                first_workbook = wb_directory / source_files[0]["name"]
                first_content = original_workbook_bytes[first_workbook.name]
                first_workbook.write_bytes(b"X" * len(first_content))
                with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                    applier._read_authoritative_sources(
                        matrix_path,
                        locators,
                        scanner=scanner,
                    )
                self.assertEqual(caught.exception.code, "WB_SOURCE_FILE_HASH_MISMATCH")

    def test_all_profiles_are_planned_in_memory_without_writes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            locators, matrix, bindings = self.build_fixture(Path(raw))
            matrix_before = copy.deepcopy(matrix)
            bindings_before = copy.deepcopy(bindings)
            before = tree_snapshot(locators.profiles_root)
            plan = applier._plan_all_profile_changes(
                locators,
                bindings,
                validate_only=True,
            )
            after = tree_snapshot(locators.profiles_root)
            self.assertEqual(after, before)
            self.assertEqual(matrix, matrix_before)
            self.assertEqual(bindings, bindings_before)
            self.assertEqual(plan.summary["profile_count"], 2)
            self.assertEqual(plan.summary["planned_write_count"], 8)
            self.assertFalse(plan.summary["writes_performed"])
            self.assertEqual(len(plan.writes), 8)
            self.assertNotIn(
                "holstory_size_renderer_override.py",
                {item.target.name for item in plan.writes},
            )
            runner_write = next(
                item for item in plan.writes if item.target.name == "run_profile_preview.py"
            )
            runner_source = runner_write.content.decode("utf-8")
            self.assertNotIn(str(locators.generator_runtime_root), runner_source)
            self.assertNotIn(str(locators.profiles_root), runner_source)
            for forbidden in (
                "import hero",
                "import project_generator",
                "import cv2",
                "from pathlib",
                "open(",
                "read_text",
                "read_bytes",
                "mkdir(",
                "json.loads",
            ):
                with self.subTest(forbidden=forbidden):
                    self.assertNotIn(forbidden, runner_source)
            namespace = {"__name__": "synthetic_runner_test"}
            exec(compile(runner_source, "<synthetic-runner>", "exec"), namespace)
            self.assertEqual(
                namespace["blocked_result"](),
                {
                    "status": "BLOCKED",
                    "code": "GENERATOR_EXECUTION_LOCKED_DURING_STABILIZATION",
                    "release_execution_allowed": False,
                    "reads_performed": False,
                    "writes_performed": False,
                },
            )
            with redirect_stdout(StringIO()) as output:
                self.assertEqual(namespace["main"](), 2)
            self.assertEqual(json.loads(output.getvalue())["status"], "BLOCKED")

            product_writes = [
                item for item in plan.writes if item.target.name == "product_data.json"
            ]
            self.assertEqual(len(product_writes), 2)
            contract = {
                "version": "1.0",
                "status": "ACCEPTED_MATRIX_BOUND",
                "matrix_sha256": applier.ACCEPTED_MATRIX_SHA256,
                "product_scope_source": "PRODUCT_UPLOAD_EXCEL",
                "wb_identity_source": "WB_CABINET_EXPORT",
                "join_rule": "EXACT_FULL_SELLER_ARTICLE_ONLY",
                "release_execution_allowed": False,
            }
            for planned in product_writes:
                payload = json.loads(planned.content.decode("utf-8"))
                for product in payload["artworks"].values():
                    self.assertTrue(product["binding_verified"])
                    self.assertEqual(product["binding_contract"], contract)
                    self.assertEqual(product["format"], "VERTICAL")
                    self.assertEqual(product["artwork_format"], "VERTICAL")
                    self.assertEqual(product["orientation"], "Portrait")
                    self.assertTrue(product["group_profile_id"].startswith("SYNTH-PROFILE-"))
                    self.assertIsInstance(product["artwork_id"], str)
                    self.assertTrue(product["artwork_id"])
                    self.assertFalse(product["release_execution_allowed"])
                    self.assertEqual(len(product["size_variants"]), 6)
                    for variant in product["size_variants"]:
                        self.assertIs(type(variant["width_cm"]), int)
                        self.assertIs(type(variant["height_cm"]), int)
                        self.assertGreater(variant["width_cm"], 0)
                        self.assertGreater(variant["height_cm"], 0)
                        self.assertEqual(variant["format"], "VERTICAL")
                        self.assertTrue(variant["source_size"])
                        self.assertIs(variant["release_allowed"], False)
                        self.assertIn("seller_article", variant)
                        self.assertIn("wb_article", variant)
                        self.assertIn("barcode", variant)

            project_writes = [
                item for item in plan.writes if item.target.name == "project.json"
            ]
            self.assertEqual(len(project_writes), 2)
            for planned in project_writes:
                payload = json.loads(planned.content.decode("utf-8"))
                self.assertEqual(payload["size_variant_sources"], [])
                self.assertEqual(payload["artwork_format_overrides"], {})

    def test_pure_bound_product_record_is_deep_copied_and_exact(self) -> None:
        matrix = synthetic_matrix()
        upload_records, wb_by_article = applier._matrix_authoritative_records(matrix)
        binding = applier._build_bindings(matrix, upload_records, wb_by_article)[900001]
        selected = binding["variants"][0]
        existing = {
            "seller_article": selected["seller_article"],
            "size_variants": [
                {
                    "seller_article": selected["seller_article"],
                    "sku_id": "SYNTH-SKU",
                    "variant_code": "SYNTH-VARIANT",
                }
            ],
            "registry_sync": {"sku_verified": True},
        }
        existing_before = copy.deepcopy(existing)
        binding_before = copy.deepcopy(binding)
        with (
            patch("builtins.open", side_effect=AssertionError("I/O forbidden")),
            patch.object(Path, "read_text", side_effect=AssertionError("I/O forbidden")),
            patch.object(Path, "write_text", side_effect=AssertionError("I/O forbidden")),
            patch.object(Path, "mkdir", side_effect=AssertionError("I/O forbidden")),
        ):
            product = applier._build_bound_product_record(existing, binding)
        self.assertEqual(existing, existing_before)
        self.assertEqual(binding, binding_before)
        self.assertIsNot(product, existing)
        self.assertIsNot(product["size_variants"], binding["variants"])
        self.assertEqual(product["seller_article"], selected["seller_article"])
        self.assertEqual(product["group_profile_id"], binding["profile_id"])
        self.assertEqual(product["artwork_id"], str(binding["artwork_id"]))
        self.assertEqual(product["format"], binding["format"])
        self.assertEqual(product["orientation"], binding["orientation"])
        self.assertEqual(
            product["size_variants"][0]["sku_id"],
            "SYNTH-SKU",
        )
        self.assertEqual(
            product["binding_contract"]["matrix_sha256"],
            applier.ACCEPTED_MATRIX_SHA256,
        )
        for expected, actual in zip(binding["variants"], product["size_variants"]):
            for field in (
                "seller_article",
                "wb_article",
                "barcode",
                "source_size",
                "format",
                "width_cm",
                "height_cm",
            ):
                with self.subTest(field=field):
                    self.assertEqual(actual[field], expected[field])
            self.assertIs(actual["release_allowed"], False)

    def test_bound_artwork_identity_matches_catalog_key_without_trimming(self) -> None:
        matrix = synthetic_matrix()
        upload_records, wb_by_article = applier._matrix_authoritative_records(matrix)
        binding = applier._build_bindings(matrix, upload_records, wb_by_article)[900001]
        selected = binding["variants"][0]["seller_article"]
        existing = {
            "artwork_id": "900001",
            "seller_article": selected,
            "size_variants": [],
            "registry_sync": {"sku_verified": False},
        }
        product = applier._build_bound_product_record(
            existing,
            binding,
            catalog_key="900001",
        )
        self.assertEqual(product["artwork_id"], "900001")

        for catalog_key in (" 900001", "900001 ", "0900001"):
            with self.subTest(catalog_key_kind="nonexact"):
                with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                    applier._build_bound_product_record(
                        existing,
                        binding,
                        catalog_key=catalog_key,
                    )
                self.assertEqual(caught.exception.code, "BOUND_PRODUCT_CATALOG_KEY_MISMATCH")
        for catalog_key in (900001, True, ""):
            with self.subTest(catalog_key_kind="invalid-type"):
                with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                    applier._build_bound_product_record(
                        existing,
                        binding,
                        catalog_key=catalog_key,
                    )
                self.assertEqual(caught.exception.code, "BOUND_PRODUCT_CATALOG_KEY_INVALID")

    def test_bound_artwork_identity_rejects_bool_and_existing_integer_seams(self) -> None:
        matrix = synthetic_matrix()
        upload_records, wb_by_article = applier._matrix_authoritative_records(matrix)
        binding = applier._build_bindings(matrix, upload_records, wb_by_article)[900001]
        selected = binding["variants"][0]["seller_article"]
        for existing_artwork_id in (900001, True):
            existing = {
                "artwork_id": existing_artwork_id,
                "seller_article": selected,
                "size_variants": [],
                "registry_sync": {"sku_verified": False},
            }
            with self.subTest(existing_kind=type(existing_artwork_id).__name__):
                with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                    applier._build_bound_product_record(existing, binding)
                self.assertEqual(
                    caught.exception.code,
                    "BOUND_PRODUCT_EXISTING_ARTWORK_INVALID",
                )

        nonexact_existing = {
            "artwork_id": "900001 ",
            "seller_article": selected,
            "size_variants": [],
            "registry_sync": {"sku_verified": False},
        }
        with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
            applier._build_bound_product_record(nonexact_existing, binding)
        self.assertEqual(
            caught.exception.code,
            "BOUND_PRODUCT_EXISTING_ARTWORK_MISMATCH",
        )

        invalid_binding = copy.deepcopy(binding)
        invalid_binding["artwork_id"] = True
        existing = {
            "seller_article": selected,
            "size_variants": [],
            "registry_sync": {"sku_verified": False},
        }
        with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
            applier._build_bound_product_record(existing, invalid_binding)
        self.assertEqual(caught.exception.code, "BOUND_PRODUCT_ARTWORK_INVALID")

    def test_pure_bound_product_record_requires_integer_physical_dimensions(self) -> None:
        matrix = synthetic_matrix()
        upload_records, wb_by_article = applier._matrix_authoritative_records(matrix)
        binding = applier._build_bindings(matrix, upload_records, wb_by_article)[900001]
        selected = binding["variants"][0]["seller_article"]
        existing = {
            "seller_article": selected,
            "size_variants": [],
            "registry_sync": {"sku_verified": False},
        }
        binding["variants"][0]["width_cm"] = "10"
        with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
            applier._build_bound_product_record(existing, binding)
        self.assertEqual(caught.exception.code, "BOUND_PRODUCT_DIMENSION_INVALID")

    def test_pure_bound_product_record_rejects_nonexact_selected_identity(self) -> None:
        matrix = synthetic_matrix()
        upload_records, wb_by_article = applier._matrix_authoritative_records(matrix)
        binding = applier._build_bindings(matrix, upload_records, wb_by_article)[900001]
        selected = binding["variants"][0]["seller_article"]
        existing = {
            "seller_article": selected.replace("\u0445", "x"),
            "size_variants": [],
            "registry_sync": {"sku_verified": False},
        }
        with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
            applier._build_bound_product_record(existing, binding)
        self.assertEqual(caught.exception.code, "PROFILE_SELECTED_ARTICLE_MISMATCH")

    def test_retired_renderer_override_is_fail_closed_and_side_effect_free(self) -> None:
        source = applier._renderer_override_source()
        for forbidden in (
            "import hero",
            "import project_generator",
            "import cv2",
            "from pathlib",
            "open(",
            "read_text",
            "read_bytes",
            "mkdir(",
        ):
            with self.subTest(forbidden=forbidden):
                self.assertNotIn(forbidden, source)
        namespace = {"__name__": "synthetic_override_test"}
        exec(compile(source, "<synthetic-override>", "exec"), namespace)
        with self.assertRaises(RuntimeError):
            namespace["install"](Mock())

    def test_case_alias_profile_ids_block_before_profile_reads_or_writes(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            _, _, locators = make_locator_tree(root)
            matrix = synthetic_matrix(
                profile_ids=("SYNTH-PROFILE-A", "synth-profile-a"),
                artwork_ids=(900001, 900002),
            )
            upload_records, wb_by_article = applier._matrix_authoritative_records(matrix)
            bindings = applier._build_bindings(matrix, upload_records, wb_by_article)
            create_profile_workspaces(locators, matrix)
            before = tree_snapshot(locators.profiles_root)
            with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                applier._plan_all_profile_changes(
                    locators,
                    bindings,
                    validate_only=True,
                )
            self.assertEqual(caught.exception.code, "PROFILE_WORKSPACE_COLLISION")
            self.assertEqual(tree_snapshot(locators.profiles_root), before)

    def test_windows_aliased_profile_names_are_unsafe(self) -> None:
        for profile_id in (
            "SYNTH-PROFILE.",
            "CON",
            "con.json",
            "PRN",
            "AUX.preview",
            "NUL",
            "COM1",
            "com9.profile",
            "LPT1",
            "lpt9.preview",
        ):
            with self.subTest(profile_id=profile_id):
                with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                    applier._safe_profile_id(profile_id)
                self.assertEqual(caught.exception.code, "PROFILE_ID_UNSAFE")

    def test_late_profile_failure_leaves_every_profile_unchanged(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            locators, matrix, bindings = self.build_fixture(Path(raw))
            second = matrix["artworks"][1]
            second_catalog = locators.profiles_root / second["group_profile_id"] / "product_data.json"
            write_json(second_catalog, {"artworks": {}})
            before = tree_snapshot(locators.profiles_root)
            with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                applier._plan_all_profile_changes(
                    locators,
                    bindings,
                    validate_only=True,
                )
            self.assertEqual(caught.exception.code, "PROFILE_ARTWORK_MISSING")
            self.assertEqual(tree_snapshot(locators.profiles_root), before)
            first_workspace = (
                locators.profiles_root / matrix["artworks"][0]["group_profile_id"]
            )
            self.assertFalse((first_workspace / "size_wb_binding_manifest.json").exists())
            self.assertFalse((first_workspace / "holstory_size_renderer_override.py").exists())

    def test_non_regular_new_target_blocks_complete_plan_without_writes(self) -> None:
        for target_name in ("size_wb_binding_manifest.json",):
            with self.subTest(target=target_name), tempfile.TemporaryDirectory() as raw:
                locators, matrix, bindings = self.build_fixture(Path(raw))
                first_workspace = (
                    locators.profiles_root / matrix["artworks"][0]["group_profile_id"]
                )
                blocked_target = first_workspace / target_name
                blocked_target.mkdir()
                before = tree_snapshot(locators.profiles_root)
                with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                    applier._plan_all_profile_changes(
                        locators,
                        bindings,
                        validate_only=True,
                    )
                self.assertEqual(caught.exception.code, "PLAN_TARGET_NOT_REGULAR_FILE")
                self.assertEqual(tree_snapshot(locators.profiles_root), before)
                self.assertTrue(blocked_target.is_dir())

    def test_full_plan_preflight_requires_the_profile_staging_marker(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            locators, _, bindings = self.build_fixture(Path(raw))
            marker = locators.profile_staging_root / binding_runtime.PROFILE_STAGING_MARKER
            marker.write_bytes(b"INVALID SYNTHETIC MARKER\n")
            before = tree_snapshot(locators.profiles_root)
            with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                applier._plan_all_profile_changes(
                    locators,
                    bindings,
                    validate_only=True,
                )
            self.assertEqual(caught.exception.code, "PROFILE_PLAN_MARKER_INVALID")
            self.assertEqual(tree_snapshot(locators.profiles_root), before)

    def test_missing_selected_identity_and_duplicate_identity_fail_closed(self) -> None:
        for defect in ("missing-selected", "duplicate"):
            with self.subTest(defect=defect), tempfile.TemporaryDirectory() as raw:
                locators, matrix, bindings = self.build_fixture(Path(raw))
                artwork = matrix["artworks"][0]
                product_path = (
                    locators.profiles_root
                    / artwork["group_profile_id"]
                    / "product_data.json"
                )
                catalog = json.loads(product_path.read_text(encoding="utf-8"))
                product = catalog["artworks"][str(artwork["artwork_id"])]
                if defect == "missing-selected":
                    product["seller_article"] = None
                    expected_code = "PROFILE_SELECTED_ARTICLE_MISSING"
                else:
                    product["size_variants"] = [
                        copy.deepcopy(product["size_variants"][0]),
                        copy.deepcopy(product["size_variants"][0]),
                    ]
                    expected_code = "PROFILE_SELLER_ARTICLE_DUPLICATE"
                write_json(product_path, catalog)
                before = tree_snapshot(locators.profiles_root)
                with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
                    applier._plan_all_profile_changes(
                        locators,
                        bindings,
                        validate_only=True,
                    )
                self.assertEqual(caught.exception.code, expected_code)
                self.assertEqual(tree_snapshot(locators.profiles_root), before)

    def test_planner_and_legacy_apply_are_locked_for_non_validation(self) -> None:
        with self.assertRaises(binding_runtime.BindingSafetyError) as caught:
            applier._plan_all_profile_changes(None, {}, validate_only=False)
        self.assertEqual(caught.exception.code, "APPLY_LOCKED")
        with self.assertRaises(binding_runtime.BindingSafetyError):
            applier._apply_to_profile_workspaces(Path("SYNTHETIC"), {})


class TransactionTests(unittest.TestCase):
    def mark_synthetic_root(self, root: Path) -> None:
        (root / binding_runtime.SYNTHETIC_TEST_MARKER).write_bytes(
            binding_runtime.SYNTHETIC_TEST_MARKER_BYTES
        )

    def make_plan(self, root: Path, *, include_new: bool = False):
        first = root / "first.json"
        second = root / "second.json"
        first.write_bytes(b"before-first")
        second.write_bytes(b"before-second")
        writes = [
            binding_runtime.planned_write(first, b"after-first"),
            binding_runtime.planned_write(second, b"after-second"),
        ]
        new_target = root / "new.json"
        if include_new:
            writes.append(binding_runtime.planned_write(new_target, b"after-new"))
        return (
            binding_runtime.TransactionPlan(tuple(writes), {"synthetic": True}),
            first,
            second,
            new_target,
        )

    def assert_no_transaction_artifacts(self, root: Path) -> None:
        names = [path.name for path in root.iterdir()]
        self.assertFalse(any(name.endswith(".bak") or name.endswith(".tmp") for name in names))

    def test_direct_transaction_commit_is_locked(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            plan, first, second, _ = self.make_plan(root)
            before = (first.read_bytes(), second.read_bytes())
            with self.assertRaises(binding_runtime.TransactionError) as caught:
                binding_runtime.commit_transaction(plan, root)
            self.assertEqual(caught.exception.code, "APPLY_LOCKED")
            self.assertEqual((first.read_bytes(), second.read_bytes()), before)

    def test_read_only_full_plan_rejects_case_alias_target_collision(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            (root / binding_runtime.PROFILE_STAGING_MARKER).write_bytes(
                binding_runtime.PROFILE_STAGING_MARKER_BYTES
            )
            parent = root / "profiles" / "SYNTH-PROFILE"
            parent.mkdir(parents=True)
            upper = parent / "Future.json"
            lower = parent / "future.json"
            plan = binding_runtime.TransactionPlan(
                (
                    binding_runtime.planned_write(upper, b"upper"),
                    binding_runtime.planned_write(lower, b"lower"),
                ),
                {"status": "SYNTHETIC_PREFLIGHT"},
            )
            with self.assertRaises(binding_runtime.TransactionError) as caught:
                binding_runtime.validate_profile_plan_read_only(plan, root)
            self.assertEqual(caught.exception.code, "TRANSACTION_TARGET_DUPLICATE")
            self.assertFalse(upper.exists())
            self.assertFalse(lower.exists())

    def test_test_transaction_engine_rejects_unmarked_or_non_test_temp_root(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            plan, first, second, _ = self.make_plan(root)
            before = (first.read_bytes(), second.read_bytes())
            with self.assertRaises(binding_runtime.TransactionError) as caught:
                binding_runtime.commit_transaction_for_synthetic_test(plan, root)
            self.assertEqual(
                caught.exception.code, "SYNTHETIC_TRANSACTION_BOUNDARY_REQUIRED"
            )
            with self.assertRaises(binding_runtime.TransactionError):
                binding_runtime._commit_transaction_synthetic(
                    plan,
                    root,
                    fail_after_promotions=None,
                )
            self.assertEqual((first.read_bytes(), second.read_bytes()), before)

        with tempfile.TemporaryDirectory(
            prefix=binding_runtime.SYNTHETIC_TEST_ROOT_PREFIX
        ) as raw:
            root = Path(raw)
            plan, first, second, _ = self.make_plan(root)
            before = (first.read_bytes(), second.read_bytes())
            with self.assertRaises(binding_runtime.TransactionError) as caught:
                binding_runtime.commit_transaction_for_synthetic_test(plan, root)
            self.assertEqual(
                caught.exception.code, "SYNTHETIC_TRANSACTION_MARKER_MISSING"
            )
            self.assertEqual((first.read_bytes(), second.read_bytes()), before)

    def test_synthetic_same_filesystem_commit_updates_all_targets(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=binding_runtime.SYNTHETIC_TEST_ROOT_PREFIX
        ) as raw:
            root = Path(raw)
            self.mark_synthetic_root(root)
            plan, first, second, _ = self.make_plan(root)
            binding_runtime.commit_transaction_for_synthetic_test(plan, root)
            self.assertEqual(first.read_bytes(), b"after-first")
            self.assertEqual(second.read_bytes(), b"after-second")
            self.assert_no_transaction_artifacts(root)

    def test_injected_failure_rolls_back_existing_and_new_targets(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=binding_runtime.SYNTHETIC_TEST_ROOT_PREFIX
        ) as raw:
            root = Path(raw)
            self.mark_synthetic_root(root)
            plan, first, second, new_target = self.make_plan(root, include_new=True)
            before = (first.read_bytes(), second.read_bytes())
            with self.assertRaises(binding_runtime.TransactionError) as caught:
                binding_runtime.commit_transaction_for_synthetic_test(
                    plan,
                    root,
                    fail_after_promotions=3,
                )
            self.assertEqual(caught.exception.code, "TRANSACTION_ROLLED_BACK")
            self.assertEqual((first.read_bytes(), second.read_bytes()), before)
            self.assertFalse(new_target.exists())
            self.assert_no_transaction_artifacts(root)

    def test_changed_precondition_blocks_before_any_promotion(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=binding_runtime.SYNTHETIC_TEST_ROOT_PREFIX
        ) as raw:
            root = Path(raw)
            self.mark_synthetic_root(root)
            plan, first, second, _ = self.make_plan(root)
            first_before = first.read_bytes()
            second.write_bytes(b"external-change")
            with self.assertRaises(binding_runtime.TransactionError) as caught:
                binding_runtime.commit_transaction_for_synthetic_test(plan, root)
            self.assertEqual(caught.exception.code, "TRANSACTION_PRECONDITION_CHANGED")
            self.assertEqual(first.read_bytes(), first_before)
            self.assertEqual(second.read_bytes(), b"external-change")
            self.assert_no_transaction_artifacts(root)

    def test_target_outside_transaction_root_is_blocked_without_writes(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=binding_runtime.SYNTHETIC_TEST_ROOT_PREFIX
        ) as raw, tempfile.TemporaryDirectory() as other_raw:
            root = Path(raw)
            self.mark_synthetic_root(root)
            outside = Path(other_raw) / "outside.json"
            outside.write_bytes(b"outside-before")
            plan = binding_runtime.TransactionPlan(
                (binding_runtime.planned_write(outside, b"outside-after"),),
                {"synthetic": True},
            )
            with self.assertRaises(binding_runtime.TransactionError) as caught:
                binding_runtime.commit_transaction_for_synthetic_test(plan, root)
            self.assertEqual(caught.exception.code, "TRANSACTION_TARGET_OUTSIDE_ROOT")
            self.assertEqual(outside.read_bytes(), b"outside-before")

    def test_existing_non_regular_target_is_blocked_before_mutation(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=binding_runtime.SYNTHETIC_TEST_ROOT_PREFIX
        ) as raw:
            root = Path(raw)
            self.mark_synthetic_root(root)
            target = root / "directory-target"
            target.mkdir()
            with self.assertRaises(binding_runtime.TransactionError) as caught:
                binding_runtime.planned_write(target, b"replacement")
            self.assertEqual(caught.exception.code, "PLAN_TARGET_NOT_REGULAR_FILE")
            plan = binding_runtime.TransactionPlan(
                (
                    binding_runtime.PlannedWrite(
                        target=target,
                        content=b"replacement",
                        expected_before_sha256=None,
                    ),
                ),
                {"synthetic": True},
            )
            with self.assertRaises(binding_runtime.TransactionError) as caught:
                binding_runtime.commit_transaction_for_synthetic_test(plan, root)
            self.assertEqual(
                caught.exception.code, "TRANSACTION_TARGET_NOT_REGULAR_FILE"
            )
            self.assertTrue(target.is_dir())

    def test_planned_write_rejects_symlink_and_reparse_status(self) -> None:
        target = Path("synthetic-target")
        for status in (
            Mock(st_mode=0o120777, st_file_attributes=0),
            Mock(
                st_mode=0o100666,
                st_file_attributes=getattr(
                    stat, "FILE_ATTRIBUTE_REPARSE_POINT", 1024
                ),
            ),
        ):
            with self.subTest(status=status.st_mode), patch.object(
                Path, "lstat", return_value=status
            ):
                with self.assertRaises(binding_runtime.TransactionError) as caught:
                    binding_runtime.planned_write(target, b"replacement")
                self.assertEqual(caught.exception.code, "PLAN_TARGET_NOT_REGULAR_FILE")

    def test_backup_cleanup_failure_is_reported_not_silenced(self) -> None:
        with tempfile.TemporaryDirectory(
            prefix=binding_runtime.SYNTHETIC_TEST_ROOT_PREFIX
        ) as raw:
            root = Path(raw)
            self.mark_synthetic_root(root)
            plan, first, second, _ = self.make_plan(root)
            original_unlink = Path.unlink

            def fail_backup_unlink(path, *args, **kwargs):
                if path.name.endswith(".bak"):
                    raise OSError("synthetic backup cleanup failure")
                return original_unlink(path, *args, **kwargs)

            with patch.object(Path, "unlink", new=fail_backup_unlink):
                with self.assertRaises(binding_runtime.TransactionError) as caught:
                    binding_runtime.commit_transaction_for_synthetic_test(plan, root)
            self.assertEqual(
                caught.exception.code, "TRANSACTION_BACKUP_CLEANUP_FAILED"
            )
            self.assertEqual(first.read_bytes(), b"after-first")
            self.assertEqual(second.read_bytes(), b"after-second")
            backups = list(root.glob("*.bak")) + list(root.glob(".*.bak"))
            self.assertTrue(backups)
            for backup in backups:
                backup.unlink(missing_ok=True)


class MainLockTests(unittest.TestCase):
    def test_main_apply_lock_runs_before_locator_or_matrix_access(self) -> None:
        sentinel = "DO_NOT_ECHO_SELECTED_PATH"
        output = StringIO()
        with patch.object(sys, "argv", ["binding", "--locator", sentinel]), patch.object(
            binding_runtime,
            "select_locator_path",
            side_effect=AssertionError("locator must not be read"),
        ), redirect_stdout(output):
            result = applier.main()
        self.assertEqual(result, 2)
        self.assertNotIn(sentinel, output.getvalue())
        self.assertIn('"error_code": "APPLY_LOCKED"', output.getvalue())
        main_source = APPLIER_PATH.read_text(encoding="utf-8-sig")
        self.assertNotIn('parser.add_argument(\n        "--matrix"', main_source)

    def test_unexpected_failure_is_sanitized_without_traceback_value(self) -> None:
        sentinel = "DO_NOT_ECHO_UNEXPECTED_LOCAL_VALUE"
        output = StringIO()
        with patch.object(
            sys,
            "argv",
            ["binding", "--validate-only", "--locator", "synthetic"],
        ), patch.object(
            binding_runtime,
            "select_locator_path",
            side_effect=RuntimeError(sentinel),
        ), redirect_stdout(output):
            result = applier.main()
        self.assertEqual(result, 3)
        self.assertNotIn(sentinel, output.getvalue())
        self.assertIn('"error_code": "UNEXPECTED_VALIDATION_FAILURE"', output.getvalue())

    def test_invalid_cli_argument_is_redacted(self) -> None:
        sentinel = "DO_NOT_ECHO_INVALID_CLI_VALUE"
        output = StringIO()
        errors = StringIO()
        with patch.object(
            sys,
            "argv",
            ["binding", "--unknown-local-path", sentinel],
        ), redirect_stdout(output), redirect_stderr(errors):
            result = applier.main()
        self.assertEqual(result, 2)
        self.assertNotIn(sentinel, output.getvalue())
        self.assertNotIn(sentinel, errors.getvalue())
        self.assertIn('"error_code": "CLI_ARGUMENT_INVALID"', output.getvalue())


if __name__ == "__main__":
    unittest.main()
