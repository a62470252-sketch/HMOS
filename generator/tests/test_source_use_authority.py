from __future__ import annotations

import ast
from copy import copy
import hashlib
import json
from pathlib import Path
import pickle
import sys
import unittest


RUNTIME = Path(__file__).resolve().parents[1] / "runtime"
ROOT = RUNTIME.parents[1]
sys.path.insert(0, str(RUNTIME))

import source_use_authority as subject  # noqa: E402


class SourceUseAuthorityTests(unittest.TestCase):
    def test_tracked_authority_binds_exact_preparation_and_observation_bytes(self) -> None:
        report = json.loads(
            (ROOT / "pipeline" / "all_15_source_use_authority_v2.json").read_text(
                encoding="utf-8-sig"
            )
        )
        receipt = ROOT / "pipeline" / "all_15_local_source_preparation_receipt_v2.json"
        historical = ROOT / "pipeline" / "all_15_source_use_authority_v1.json"
        rebind = ROOT / "pipeline" / "all_15_source_use_authority_rebind_request_v1.json"
        decision = ROOT / "decisions" / "2026-08-22-nine-source-use-authority-rebind.md"
        observation = ROOT / "pipeline" / "all_15_source_provenance_observation_v1.json"
        self.assertEqual(
            hashlib.sha256(receipt.read_bytes()).hexdigest(),
            report["preparation_receipt_sha256"],
        )
        self.assertEqual(
            hashlib.sha256(observation.read_bytes()).hexdigest(),
            report["provenance_observation_sha256"],
        )
        self.assertEqual(
            hashlib.sha256(historical.read_bytes()).hexdigest(),
            report["historical_source_use_authority_sha256"],
        )
        self.assertEqual(
            hashlib.sha256(rebind.read_bytes()).hexdigest(),
            report["authority_rebind_request_sha256"],
        )
        self.assertEqual(
            hashlib.sha256(decision.read_bytes()).hexdigest(),
            report["decision_sha256"],
        )
        self.assertEqual(report["historical_authority_still_matching_artwork_count"], 6)
        self.assertEqual(report["exact_rebind_accepted_artwork_count"], 9)
        self.assertEqual(report["source_use_authority_ready_artwork_count"], 15)
        self.assertEqual(report["technical_signature_verified_artwork_count"], 0)

    def test_exact_authority_is_path_free_and_does_not_overclaim_signatures(self) -> None:
        value = subject.accepted_all_15_source_use_authority()
        self.assertIs(subject.validate_source_use_authority(value), value)
        summary = subject.safe_source_use_authority_summary(value)
        self.assertEqual(summary["source_use_authority_ready_artwork_count"], 15)
        self.assertEqual(summary["technical_signature_verified_artwork_count"], 0)
        self.assertIs(summary["external_license_audit_performed"], False)
        self.assertIs(
            summary["absence_of_c2pa_jumbf_is_independent_source_use_blocker"],
            False,
        )
        self.assertIs(summary["point_of_use_reverification_required"], True)
        self.assertTrue(
            all(
                summary[key] is False
                for key in (
                    "decode_execution_allowed",
                    "render_execution_allowed",
                    "preview_execution_allowed",
                    "fast_workers_allowed",
                    "wb_action_allowed",
                    "release_execution_allowed",
                    "publication_allowed",
                    "push_allowed",
                )
            )
        )
        rendered = repr(summary)
        self.assertNotIn("\\", rendered)
        self.assertNotIn("C:/", rendered)

    def test_mutation_copy_pickle_and_deleted_slot_fail_closed(self) -> None:
        value = subject.accepted_all_15_source_use_authority()
        for operation in (lambda: copy(value), lambda: pickle.dumps(value)):
            with self.assertRaises(subject.SourceUseAuthorityError):
                operation()
        object.__setattr__(value, "technical_signature_verified_artwork_count", 15)
        with self.assertRaisesRegex(subject.SourceUseAuthorityError, "^SUA001_AUTHORITY_INVALID$"):
            subject.validate_source_use_authority(value)
        value = subject.accepted_all_15_source_use_authority()
        object.__delattr__(value, "status")
        with self.assertRaisesRegex(subject.SourceUseAuthorityError, "^SUA001_AUTHORITY_INVALID$"):
            subject.validate_source_use_authority(value)

    def test_module_has_no_file_decode_render_network_or_process_calls(self) -> None:
        tree = ast.parse((RUNTIME / "source_use_authority.py").read_text(encoding="utf-8"))
        names = {
            node.func.id for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name)
        }
        attributes = {
            node.func.attr for node in ast.walk(tree)
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
        }
        forbidden = {
            "open", "read_bytes", "write_bytes", "read_text", "write_text",
            "load_rgb", "render_flat_slide", "run", "Popen", "urlopen", "socket",
        }
        self.assertFalse((names | attributes) & forbidden)


if __name__ == "__main__":
    unittest.main()
