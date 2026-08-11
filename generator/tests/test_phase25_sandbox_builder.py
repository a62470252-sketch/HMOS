from __future__ import annotations

import copy
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path, PurePosixPath, PureWindowsPath
import pickle
import sys
import unittest


GENERATOR_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(GENERATOR_ROOT / "runtime"))

from phase25_sandbox import builder, errors, trusted_pins  # noqa: E402


def _digest(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


def _file_records() -> list[dict[str, object]]:
    paths = {
        "python.exe": ("cpython_runtime", b"python"),
        "python3.dll": ("cpython_runtime", b"python3"),
        "python313.dll": ("cpython_runtime", b"python313"),
        "python313.zip": ("cpython_runtime", b"stdlib"),
        "python313._pth": ("python_path_config", b"python313.zip\n.\nLib\\site-packages\n"),
        "phase25_synthetic_worker.py": ("synthetic_worker", b"reviewed-worker"),
        "notices/cpython-LICENSE.txt": ("license_notice", b"cpython-license"),
        "notices/numpy-LICENSE.txt": ("license_notice", b"numpy-license"),
        "notices/opencv-python-headless-LICENSE.txt": ("license_notice", b"opencv-license"),
        "SBOM.spdx.json": ("sbom", b"{}"),
        "Lib/site-packages/numpy/__init__.py": ("numpy_runtime", b""),
        "Lib/site-packages/cv2/cv2.pyd": ("opencv_runtime", b"cv2"),
    }
    return [
        {
            "path": path,
            "role": role,
            "size_bytes": len(content),
            "sha256": _digest(content),
        }
        for path, (role, content) in paths.items()
    ]


def _manifest_files(records: list[dict[str, object]]) -> tuple[builder.ManifestFile, ...]:
    return tuple(
        builder.ManifestFile(
            str(record["path"]),
            str(record["role"]),
            int(record["size_bytes"]),
            str(record["sha256"]),
        )
        for record in records
    )


def _archive_records(pins: trusted_pins.ReviewedPinSet) -> list[dict[str, object]]:
    return [
        {
            "artifact_id": pin.artifact_id,
            "package": pin.package,
            "version": pin.version,
            "distribution_tag": pin.distribution_tag,
            "filename": pin.filename,
            "source_url": pin.source_url,
            "size_bytes": pin.size_bytes,
            "sha256": pin.sha256,
        }
        for pin in pins.archives
    ]


def _fixture():
    pins = trusted_pins.reviewed_pin_set()
    records = _file_records()
    files = _manifest_files(records)
    tree_hash = builder._tree_digest(files)
    document = {
        "schema": builder.MANIFEST_SCHEMA,
        "bundle_relative_id": trusted_pins.BUNDLE_RELATIVE_ID,
        "appcontainer_moniker": trusted_pins.APPCONTAINER_MONIKER,
        "target": {
            "cpython": {
                "version": trusted_pins.CPYTHON_VERSION,
                "distribution_tag": trusted_pins.CPYTHON_DISTRIBUTION_TAG,
            },
            "numpy": {
                "version": trusted_pins.NUMPY_VERSION,
                "distribution_tag": trusted_pins.NUMPY_WHEEL_TAG,
            },
            "opencv": {
                "version": trusted_pins.OPENCV_VERSION,
                "distribution_tag": trusted_pins.OPENCV_WHEEL_TAG,
            },
        },
        "archives": _archive_records(pins),
        "bundle_tree_sha256": tree_hash,
        "files": records,
    }
    content = json.dumps(
        document, ensure_ascii=True, sort_keys=True, separators=(",", ":")
    ).encode("utf-8")
    local = r"C:\LocalAppData"
    known = builder.KnownFolderEvidence(
        requested_local_appdata=local,
        final_local_appdata=local,
        obtained_from_known_folder_api=True,
        is_directory=True,
        is_reparse_point=False,
        reparse_ancestor_count=0,
        stable_identity=True,
        forbidden_roots=(r"D:\Repository", r"D:\OneDrive"),
        forbidden_roots_derived=True,
    )
    bundle_root = str(PureWindowsPath(local).joinpath(trusted_pins.BUNDLE_RELATIVE_ID))
    manifest_path = str(
        PureWindowsPath(local).joinpath(trusted_pins.MANIFEST_RELATIVE_ID)
    )
    manifest_evidence = builder.ExternalManifestEvidence(
        requested_path=manifest_path,
        final_path=manifest_path,
        content=content,
        size_bytes=len(content),
        sha256=_digest(content),
        is_regular_file=True,
        is_reparse_point=False,
        reparse_ancestor_count=0,
        stable_file_identity=True,
        digest_from_same_handle=True,
    )
    file_evidence = tuple(
        builder.BundleFileEvidence(
            relative_path=str(record["path"]),
            requested_path=builder.exact_bundle_path(bundle_root, str(record["path"])),
            final_path=builder.exact_bundle_path(bundle_root, str(record["path"])),
            size_bytes=int(record["size_bytes"]),
            sha256=str(record["sha256"]),
            is_regular_file=True,
            is_reparse_point=False,
            reparse_ancestor_count=0,
            stable_file_identity=True,
            digest_from_same_handle=True,
            link_count=1,
            volume_serial_number=7,
            file_id_128=index.to_bytes(16, "big"),
            alternate_data_stream_count=0,
            inspection_handle_held_through_prelaunch=True,
        )
        for index, record in enumerate(records, start=1)
    )
    directories = tuple(
        builder.BundleDirectoryEvidence(
            relative_path=relative,
            requested_path=builder.exact_bundle_path(bundle_root, relative),
            final_path=builder.exact_bundle_path(bundle_root, relative),
            is_directory=True,
            is_reparse_point=False,
            stable_identity=True,
        )
        for relative in builder._expected_directories(files)
    )
    inventory = builder.BundleInventoryEvidence(
        requested_root=bundle_root,
        final_root=bundle_root,
        root_is_directory=True,
        root_is_reparse_point=False,
        root_stable_identity=True,
        files=file_evidence,
        directories=directories,
    )
    derived = builder._new_derived_build_evidence_for_mocked_tests(
        manifest_sha256=_digest(content),
        bundle_tree_sha256=tree_hash,
        worker_sha256=next(
            str(record["sha256"])
            for record in records
            if record["path"] == "phase25_synthetic_worker.py"
        ),
    )
    return pins, known, manifest_evidence, inventory, derived, document


def _replace_file_evidence(
    value: builder.BundleFileEvidence, **changes: object
) -> builder.BundleFileEvidence:
    fields = {
        name: getattr(value, name) for name in builder.BundleFileEvidence.__slots__
    }
    fields.update(changes)
    return builder.BundleFileEvidence(**fields)


class BuilderTests(unittest.TestCase):
    def test_archive_acquisition_tuple_has_one_machine_source(self) -> None:
        pins = trusted_pins.reviewed_pin_set()
        authority = Path(trusted_pins.__file__).resolve()
        runtime = authority.parent
        for path in sorted(runtime.iterdir()):
            if path.resolve() == authority or path.suffix not in {".py", ".md"}:
                continue
            text = path.read_text(encoding="utf-8")
            normalized_numbers = text.replace(",", "").replace("_", "")
            for pin in pins.archives:
                for value in (pin.filename, pin.source_url, pin.sha256):
                    with self.subTest(path=path.name, value_kind=len(value)):
                        self.assertNotIn(value, text)
                with self.subTest(path=path.name, value_kind="size"):
                    self.assertNotIn(str(pin.size_bytes), normalized_numbers)

    def test_complete_mocked_tree_prepares_without_execution_authority(self) -> None:
        pins, known, manifest, inventory, derived, _ = _fixture()
        prepared = builder.prepare_bundle_from_mocked_evidence(
            known_folder_evidence=known,
            manifest_evidence=manifest,
            inventory_evidence=inventory,
            pins=pins,
            derived_build_evidence=derived,
        )
        self.assertEqual(prepared.file_count, 12)
        self.assertTrue(prepared.exact_paths_verified)
        self.assertTrue(prepared.non_reparse_verified)
        self.assertFalse(prepared.real_execution_allowed)
        self.assertNotIn(r"C:\LocalAppData", repr(prepared))

    def test_official_archive_pins_are_exact_and_arbitrary_substitution_fails(self) -> None:
        pins = trusted_pins.reviewed_pin_set()
        self.assertEqual(len(pins.archives), 3)
        forged = replace(pins.archives[0], sha256="0" * 64)
        with self.assertRaises(errors.Phase25SandboxError) as caught:
            trusted_pins._new_pin_set_for_validation(
                appcontainer_moniker=trusted_pins.APPCONTAINER_MONIKER,
                archives=(forged, *pins.archives[1:]),
            )
        self.assertEqual(caught.exception.code, errors.PINS_UNAVAILABLE)

    def test_unlisted_file_missing_directory_and_reparse_fail_closed(self) -> None:
        pins, known, manifest, inventory, derived, _ = _fixture()
        variants = (
            builder.BundleInventoryEvidence(
                requested_root=inventory.requested_root,
                final_root=inventory.final_root,
                root_is_directory=True,
                root_is_reparse_point=False,
                root_stable_identity=True,
                files=inventory.files + (inventory.files[0],),
                directories=inventory.directories,
            ),
            builder.BundleInventoryEvidence(
                requested_root=inventory.requested_root,
                final_root=inventory.final_root,
                root_is_directory=True,
                root_is_reparse_point=False,
                root_stable_identity=True,
                files=inventory.files,
                directories=inventory.directories[:-1],
            ),
            builder.BundleInventoryEvidence(
                requested_root=inventory.requested_root,
                final_root=inventory.final_root,
                root_is_directory=True,
                root_is_reparse_point=True,
                root_stable_identity=True,
                files=inventory.files,
                directories=inventory.directories,
            ),
        )
        for variant in variants:
            with self.subTest(variant=repr(variant)):
                with self.assertRaises(errors.Phase25SandboxError):
                    builder.prepare_bundle_from_mocked_evidence(
                        known_folder_evidence=known,
                        manifest_evidence=manifest,
                        inventory_evidence=variant,
                        pins=pins,
                        derived_build_evidence=derived,
                    )

    def test_alias_paths_and_file_directory_prefix_collisions_are_rejected(self) -> None:
        for value in (
            ".",
            "../escape",
            "AUX.txt",
            "name. ",
            "Lib\\site-packages/x.py",
            "lib//x.py",
            "x:y",
        ):
            with self.subTest(value=value):
                with self.assertRaises(errors.Phase25SandboxError):
                    builder.validate_relative_bundle_path(value)
        _pins, _known, _manifest, _inventory, derived, _document = _fixture()
        records = _file_records() + [
            {"path": "collision", "role": "cpython_runtime", "size_bytes": 0, "sha256": _digest(b"")},
            {"path": "collision/child", "role": "cpython_runtime", "size_bytes": 0, "sha256": _digest(b"")},
        ]
        with self.assertRaises(errors.Phase25SandboxError) as caught:
            builder._validate_files(records, derived)
        self.assertEqual(caught.exception.code, errors.MANIFEST_INVALID)

    def test_noncanonical_absolute_evidence_path_is_rejected_before_compare(self) -> None:
        pins, known, manifest, inventory, derived, _ = _fixture()
        first = inventory.files[0]
        forged = builder.BundleFileEvidence(
            relative_path=first.relative_path,
            requested_path=first.requested_path.replace("\\", "/"),
            final_path=first.final_path,
            size_bytes=first.size_bytes,
            sha256=first.sha256,
            is_regular_file=True,
            is_reparse_point=False,
            reparse_ancestor_count=0,
            stable_file_identity=True,
            digest_from_same_handle=True,
            link_count=first.link_count,
            volume_serial_number=first.volume_serial_number,
            file_id_128=first.file_id_128,
            alternate_data_stream_count=first.alternate_data_stream_count,
            inspection_handle_held_through_prelaunch=True,
        )
        bad_inventory = builder.BundleInventoryEvidence(
            requested_root=inventory.requested_root,
            final_root=inventory.final_root,
            root_is_directory=True,
            root_is_reparse_point=False,
            root_stable_identity=True,
            files=(forged, *inventory.files[1:]),
            directories=inventory.directories,
        )
        with self.assertRaises(errors.Phase25SandboxError) as caught:
            builder.prepare_bundle_from_mocked_evidence(
                known_folder_evidence=known,
                manifest_evidence=manifest,
                inventory_evidence=bad_inventory,
                pins=pins,
                derived_build_evidence=derived,
            )
        self.assertEqual(caught.exception.code, errors.PATH_INVALID)

    def test_file_identity_link_ads_and_held_handle_evidence_fail_closed(self) -> None:
        pins, known, manifest, inventory, derived, _ = _fixture()
        first, second = inventory.files[:2]
        variants = (
            _replace_file_evidence(first, link_count=2),
            _replace_file_evidence(first, alternate_data_stream_count=1),
            _replace_file_evidence(
                first, inspection_handle_held_through_prelaunch=False
            ),
            _replace_file_evidence(first, file_id_128=b"short"),
            _replace_file_evidence(
                second,
                volume_serial_number=first.volume_serial_number,
                file_id_128=first.file_id_128,
            ),
        )
        for forged in variants:
            with self.subTest(path=forged.relative_path):
                files = tuple(
                    forged if item.relative_path == forged.relative_path else item
                    for item in inventory.files
                )
                bad_inventory = builder.BundleInventoryEvidence(
                    requested_root=inventory.requested_root,
                    final_root=inventory.final_root,
                    root_is_directory=True,
                    root_is_reparse_point=False,
                    root_stable_identity=True,
                    files=files,
                    directories=inventory.directories,
                )
                with self.assertRaises(errors.Phase25SandboxError) as caught:
                    builder.prepare_bundle_from_mocked_evidence(
                        known_folder_evidence=known,
                        manifest_evidence=manifest,
                        inventory_evidence=bad_inventory,
                        pins=pins,
                        derived_build_evidence=derived,
                    )
                self.assertEqual(caught.exception.code, errors.FILE_EVIDENCE_INVALID)

    def test_known_folder_must_be_outside_repository_and_onedrive_roots(self) -> None:
        pins, known, manifest, inventory, derived, _ = _fixture()
        bad_known = builder.KnownFolderEvidence(
            requested_local_appdata=known.requested_local_appdata,
            final_local_appdata=known.final_local_appdata,
            obtained_from_known_folder_api=True,
            is_directory=True,
            is_reparse_point=False,
            reparse_ancestor_count=0,
            stable_identity=True,
            forbidden_roots=(r"C:\LocalAppData",),
            forbidden_roots_derived=True,
        )
        with self.assertRaises(errors.Phase25SandboxError) as caught:
            builder.prepare_bundle_from_mocked_evidence(
                known_folder_evidence=bad_known,
                manifest_evidence=manifest,
                inventory_evidence=inventory,
                pins=pins,
                derived_build_evidence=derived,
            )
        self.assertEqual(caught.exception.code, errors.PATH_INVALID)

    def test_path_bearing_values_deny_copy_pickle_state_json_and_repr_leaks(self) -> None:
        pins, known, manifest, inventory, derived, _ = _fixture()
        prepared = builder.prepare_bundle_from_mocked_evidence(
            known_folder_evidence=known,
            manifest_evidence=manifest,
            inventory_evidence=inventory,
            pins=pins,
            derived_build_evidence=derived,
        )
        sentinel = r"C:\LocalAppData"
        values = (pins, known, manifest, inventory, inventory.files[0], derived, prepared)
        for value in values:
            with self.subTest(value=type(value).__name__):
                self.assertNotIn(sentinel, repr(value))
                for operation in (
                    copy.copy,
                    copy.deepcopy,
                    pickle.dumps,
                    asdict,
                    vars,
                    json.dumps,
                ):
                    with self.assertRaises(TypeError) as caught:
                        operation(value)
                    self.assertNotIn(sentinel, repr(caught.exception))

    def test_operational_builder_remains_locked(self) -> None:
        with self.assertRaises(errors.Phase25SandboxError) as caught:
            builder.prepare_reviewed_bundle()
        self.assertEqual(caught.exception.code, errors.PREPARATION_ONLY)


if __name__ == "__main__":
    unittest.main()
