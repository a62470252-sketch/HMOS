from __future__ import annotations

import importlib.util
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "verify_phase2_staged.py"
SPEC = importlib.util.spec_from_file_location("verify_phase2_staged", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
verify = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verify)


class Phase2VerifierTests(unittest.TestCase):
    def test_staged_parser_does_not_hide_delete_or_rename_paths(self) -> None:
        changes = verify.parse_staged_changes(
            b"M\0generator/runtime/hero.py\0"
            b"D\0stabilization/rescue/evidence.bin\0"
            b"R100\0stabilization/rescue/old.bin\0moved/evidence.bin\0"
        )
        self.assertEqual([item["kind"] for item in changes], ["M", "D", "R"])
        self.assertIsNone(changes[1]["content_path"])
        self.assertEqual(
            changes[2]["paths"],
            ["stabilization/rescue/old.bin", "moved/evidence.bin"],
        )

    def test_forbidden_paths_follow_local_state_policy(self) -> None:
        forbidden = (
            "generator/runtime/.runtime/cache.json",
            "generator/runtime/output/card.png",
            "generator/config/project.local.json",
            "generator/runtime/approval_data/state.json",
            "generator/runtime/generated_masks/mask.png",
            "data/controlled/product.xlsx",
            "outputs/run/report.json",
            "release/renders/card.png",
            "artifacts/generated/package.zip",
            "credentials.local.yaml",
            ".env.production",
        )
        for path in forbidden:
            with self.subTest(path=path):
                self.assertTrue(verify.is_forbidden_live_path(path))

    def test_reviewed_examples_and_source_are_allowed(self) -> None:
        allowed = (
            "generator/config/project.base.json",
            "generator/config/product_data.example.json",
            "generator/runtime/project_generator.py",
            "generator/runtime/template/mask.png",
            ".env.example",
        )
        for path in allowed:
            with self.subTest(path=path):
                self.assertFalse(verify.is_forbidden_live_path(path))

    def test_json_secret_assignment_is_detected_without_echoing_value(self) -> None:
        pattern = verify.compile_secret_patterns()["literal_secret_assignment"]
        sample = b'{"pass' + b'word": "' + b'synthetic-value-123"}'
        self.assertIsNotNone(pattern.search(sample))

    def test_documented_placeholders_are_not_secret_hits(self) -> None:
        pattern = verify.compile_secret_patterns()["literal_secret_assignment"]
        samples = (
            b'{"pass' + b'word": "${PASSWORD}"}',
            b'client_' + b'secret = "<REDACTED>"',
            b'api_' + b'key: "<PLACEHOLDER>"',
        )
        for sample in samples:
            with self.subTest(sample_length=len(sample)):
                self.assertIsNone(pattern.search(sample))


if __name__ == "__main__":
    unittest.main()
