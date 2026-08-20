import ast
import hashlib
import json
import struct
import sys
import tempfile
import unittest
from pathlib import Path
import zlib


RUNTIME_ROOT = Path(__file__).resolve().parents[1] / "runtime"
PIPELINE_ROOT = Path(__file__).resolve().parents[2] / "pipeline"
sys.path.insert(0, str(RUNTIME_ROOT))

import batch_preparation_stages
import source_provenance_preflight as provenance


def _jpeg(identity: str, *, manifest: bool = False) -> bytes:
    comment = identity.encode("ascii")
    segments = [b"\xff\xfe" + struct.pack(">H", len(comment) + 2) + comment]
    if manifest:
        payload = (
            b"jumb c2pa OpenAI c2pa.created trainedAlgorithmicMedia"
        )
        segments.append(
            b"\xff\xeb" + struct.pack(">H", len(payload) + 2) + payload
        )
    return b"\xff\xd8" + b"".join(segments) + b"\xff\xd9"


def _png_chunk(kind: bytes, payload: bytes) -> bytes:
    return (
        struct.pack(">I", len(payload))
        + kind
        + payload
        + struct.pack(">I", zlib.crc32(kind + payload) & 0xFFFFFFFF)
    )


def _png(*, manifest: bool) -> bytes:
    ihdr = struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0)
    chunks = [_png_chunk(b"IHDR", ihdr)]
    if manifest:
        chunks.append(
            _png_chunk(
                b"caBX",
                b"OpenAI c2pa.created trainedAlgorithmicMedia",
            )
        )
    chunks.extend(
        [
            _png_chunk(b"IDAT", zlib.compress(b"\x00\x00\x00\x00")),
            _png_chunk(b"IEND", b""),
        ]
    )
    return b"\x89PNG\r\n\x1a\n" + b"".join(chunks)


def _receipt(records: list[dict[str, object]]) -> dict[str, object]:
    return {
        "schema": provenance.RECEIPT_SCHEMA,
        "status": provenance.EXPECTED_RECEIPT_STATUS,
        "date": "2026-08-21",
        "accepted_matrix_sha256": "a" * 64,
        "local_source_preparation_user_authorized": True,
        "usage_rights_all_15_confirmed": False,
        "source_content_reviewed": True,
        "source_provenance_approved": False,
        "records": records,
        "checks": {},
        "local_combined_binding": {},
        "stages": {},
        "preview_execution_allowed": False,
        "wb_action_allowed": False,
        "release_allowed": False,
        "push_allowed": False,
    }


class SourceProvenancePreflightTests(unittest.TestCase):
    def _fixture(self, root: Path, *, manifest_id: str | None = None) -> Path:
        records: list[dict[str, object]] = []
        for artwork_id in batch_preparation_stages.MATRIX_ARTWORK_IDS:
            content = _jpeg(
                artwork_id,
                manifest=artwork_id == manifest_id,
            )
            (root / f"Artwork {artwork_id}.jpg").write_bytes(content)
            records.append(
                {
                    "artwork_id": artwork_id,
                    "group_profile_id": "GP-SYNTHETIC",
                    "source_extent_px": [100, 125],
                    "source_sha256": hashlib.sha256(content).hexdigest(),
                    "shared_sha256": "b" * 64,
                    "shared_locator_sha256": "c" * 64,
                    "size_locator_sha256": "d" * 64,
                    "per_size_count": 6,
                }
            )
        receipt = root.parent / provenance_path_name()
        receipt.write_text(
            json.dumps(_receipt(records), sort_keys=True),
            encoding="utf-8",
        )
        return receipt

    def test_exact_fifteen_hashes_and_duplicate_are_path_redacted(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw)
            bank = base / "bank"
            bank.mkdir()
            receipt = self._fixture(bank, manifest_id="1042")
            duplicate = bank / "copy"
            duplicate.mkdir()
            duplicate.joinpath("1042 duplicate.jpg").write_bytes(
                (bank / "Artwork 1042.jpg").read_bytes()
            )
            result = provenance.run_source_provenance_preflight(
                source_bank=bank,
                preparation_receipt=receipt,
            )
            self.assertEqual(result["status"], provenance.STATUS)
            self.assertEqual(result["artwork_count"], 15)
            self.assertEqual(result["exact_hash_match_count"], 15)
            self.assertEqual(result["embedded_manifest_artwork_count"], 1)
            self.assertFalse(result["signature_validation_performed"])
            self.assertFalse(result["source_provenance_approved"])
            self.assertFalse(result["render_execution_allowed"])
            by_id = {item["artwork_id"]: item for item in result["records"]}
            self.assertEqual(by_id["1042"]["exact_local_copy_count"], 2)
            self.assertTrue(by_id["1042"]["openai_marker_present"])
            serialized = json.dumps(result, sort_keys=True)
            self.assertNotIn(str(base), serialized)
            self.assertNotIn("Artwork 1042.jpg", serialized)

    def test_png_crc_and_manifest_observation(self) -> None:
        observed = provenance._observe_source(_png(manifest=True), ".png")
        self.assertEqual(observed["source_container"], "PNG")
        self.assertTrue(observed["filename_extension_matches_container"])
        self.assertEqual(observed["embedded_manifest_container_count"], 1)
        self.assertTrue(observed["embedded_manifest_present"])
        self.assertTrue(observed["c2pa_created_marker_present"])
        corrupt = bytearray(_png(manifest=False))
        corrupt[-5] ^= 1
        with self.assertRaisesRegex(
            provenance.SourceProvenancePreflightError,
            "^SPP005_SOURCE_BYTES_INVALID$",
        ):
            provenance._observe_source(bytes(corrupt), ".png")

        mislabeled = provenance._observe_source(_png(manifest=False), ".jpg")
        self.assertEqual(mislabeled["source_container"], "PNG")
        self.assertFalse(mislabeled["filename_extension_matches_container"])

    def test_missing_or_changed_source_is_fixed_fail(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw)
            bank = base / "bank"
            bank.mkdir()
            receipt = self._fixture(bank)
            (bank / "Artwork 1042.jpg").write_bytes(b"changed")
            with self.assertRaisesRegex(
                provenance.SourceProvenancePreflightError,
                "^SPP004_SOURCE_SET_INVALID$",
            ):
                provenance.run_source_provenance_preflight(
                    source_bank=bank,
                    preparation_receipt=receipt,
                )

    def test_invalid_paths_and_receipt_are_fixed_fail(self) -> None:
        for hostile in (None, "", "relative", r"\\server\share\bank"):
            with self.assertRaises(provenance.SourceProvenancePreflightError):
                provenance.run_source_provenance_preflight(
                    source_bank=hostile,
                    preparation_receipt=hostile,
                )

    def test_module_has_no_write_network_process_or_decode_surface(self) -> None:
        source = (RUNTIME_ROOT / "source_provenance_preflight.py").read_text(
            encoding="utf-8"
        )
        tree = ast.parse(source)
        imported = {
            alias.name.split(".")[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        self.assertTrue(imported.isdisjoint({"socket", "subprocess", "cv2", "PIL"}))
        attributes = {
            node.func.attr
            for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        self.assertTrue(
            attributes.isdisjoint(
                {"write_bytes", "write_text", "unlink", "mkdir", "replace"}
            )
        )

    def test_tracked_observation_matches_preparation_receipt(self) -> None:
        preparation = json.loads(
            (
                PIPELINE_ROOT
                / "all_15_local_source_preparation_receipt_v1.json"
            ).read_text(encoding="utf-8")
        )
        observation = json.loads(
            (
                PIPELINE_ROOT
                / "all_15_source_provenance_observation_v1.json"
            ).read_text(encoding="utf-8")
        )
        self.assertEqual(
            observation["status"],
            "SOURCE_PROVENANCE_OBSERVED_NO_APPROVAL",
        )
        self.assertEqual(observation["artwork_count"], 15)
        self.assertEqual(observation["exact_hash_match_count"], 15)
        self.assertEqual(observation["embedded_manifest_artwork_count"], 0)
        self.assertFalse(observation["signature_validation_performed"])
        self.assertTrue(observation["technical_provenance_observed"])
        self.assertFalse(observation["source_provenance_approved"])
        self.assertTrue(observation["source_content_reviewed"])
        self.assertFalse(observation["composed_visual_qa_passed"])
        self.assertEqual(
            [item["artwork_id"] for item in observation["records"]],
            list(batch_preparation_stages.MATRIX_ARTWORK_IDS),
        )
        self.assertEqual(
            [item["source_sha256"] for item in observation["records"]],
            [item["source_sha256"] for item in preparation["records"]],
        )
        mislabeled = next(
            item
            for item in observation["records"]
            if item["artwork_id"] == "2008"
        )
        self.assertEqual(mislabeled["source_container"], "PNG")
        self.assertFalse(mislabeled["filename_extension_matches_container"])
        serialized = json.dumps(observation, sort_keys=True)
        self.assertNotIn("C:\\\\Users", serialized)
        self.assertNotIn("Desktop", serialized)

    def test_recorded_observation_validator_rejects_mutation(self) -> None:
        with tempfile.TemporaryDirectory() as raw:
            base = Path(raw)
            bank = base / "bank"
            bank.mkdir()
            receipt = self._fixture(bank)
            result = provenance.run_source_provenance_preflight(
                source_bank=bank,
                preparation_receipt=receipt,
            )
            observation = {
                "schema": provenance.OBSERVATION_SCHEMA,
                "status": result["status"],
                "date": "2026-08-21",
                "preparation_receipt_sha256": hashlib.sha256(
                    receipt.read_bytes()
                ).hexdigest(),
                **{
                    key: result[key]
                    for key in (
                        "artwork_count",
                        "exact_hash_match_count",
                        "embedded_manifest_artwork_count",
                        "signature_validation_performed",
                        "technical_provenance_observed",
                        "source_provenance_approved",
                        "source_content_reviewed",
                        "composed_visual_qa_passed",
                        "decode_execution_allowed",
                        "render_execution_allowed",
                        "preview_execution_allowed",
                        "wb_action_allowed",
                        "release_allowed",
                        "push_allowed",
                    )
                },
                "records": [
                    {
                        key: item[key]
                        for key in (
                            "artwork_id",
                            "source_sha256",
                            "source_container",
                            "byte_count",
                            "exact_local_copy_count",
                            "filename_extension_matches_container",
                            "embedded_manifest_container_count",
                            "embedded_manifest_present",
                        )
                    }
                    for item in result["records"]
                ],
            }
            observation_path = base / provenance.OBSERVATION_FILENAME
            observation_path.write_text(
                json.dumps(observation, sort_keys=True),
                encoding="utf-8",
            )
            provenance.validate_recorded_observation(
                result,
                observation_path=observation_path,
                preparation_receipt=receipt,
            )
            observation["records"][0]["byte_count"] += 1
            observation_path.write_text(
                json.dumps(observation, sort_keys=True),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(
                provenance.SourceProvenancePreflightError,
                "^SPP003_RECEIPT_INVALID$",
            ):
                provenance.validate_recorded_observation(
                    result,
                    observation_path=observation_path,
                    preparation_receipt=receipt,
                )


def provenance_path_name() -> str:
    return "all_15_local_source_preparation_receipt_v1.json"


if __name__ == "__main__":
    unittest.main()
