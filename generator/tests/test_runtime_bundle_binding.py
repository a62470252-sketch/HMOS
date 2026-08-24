from __future__ import annotations

import ast
import importlib.util
import json
from pathlib import Path
import sys
import unittest
from unittest import mock


GENERATOR = Path(__file__).resolve().parents[1]
RUNTIME = GENERATOR / "runtime"
ENTRY = RUNTIME / "runtime_bundle_entry.py"
PUBLIC = RUNTIME / "runtime_bundle_binding.py"
EXAMPLE = GENERATOR / "config" / "runtime_bundle.binding.example.json"
REQUIREMENTS = RUNTIME / "requirements.txt"
ROOT = GENERATOR.parent

spec = importlib.util.spec_from_file_location("runtime_bundle_entry", ENTRY)
assert spec is not None and spec.loader is not None
runtime = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = runtime
spec.loader.exec_module(runtime)


class RuntimeBundleBindingTests(unittest.TestCase):
    def test_examples_pin_accepted_practical_bundle(self) -> None:
        value = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        self.assertEqual(value["schema"], runtime.BINDING_SCHEMA)
        practical = value["practical_bundle"]
        self.assertEqual(practical["freeze_sha256"], runtime.PRACTICAL_PINS.freeze_sha256)
        self.assertEqual(practical["manifest_sha256"], runtime.PRACTICAL_PINS.manifest_sha256)
        self.assertEqual(practical["tree_sha256"], runtime.PRACTICAL_PINS.tree_sha256)

    def test_local_binding_is_ignored(self) -> None:
        ignore = (ROOT / ".gitignore").read_text(encoding="utf-8-sig")
        self.assertIn("**/runtime_bundle.local.json", ignore)

    def test_documentary_requirements_match_verified_runtime(self) -> None:
        active = {
            line.strip()
            for line in REQUIREMENTS.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.lstrip().startswith("#")
        }
        self.assertEqual(
            active,
            {
                "opencv-python-headless==4.14.0.94",
                "numpy==2.3.5",
                "Pillow==12.3.0",
                "openpyxl==3.1.5",
                "et_xmlfile==2.0.0",
            },
        )

    def test_only_no_write_target_arguments_are_accepted(self) -> None:
        selected, arguments = runtime._parse_public_arguments(
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "project-generator", "--", "--validate-config-only")
        )
        self.assertEqual(selected.name, "runtime_bundle.local.json")
        self.assertEqual(arguments, ("--validate-config-only",))
        selected, arguments = runtime._parse_public_arguments(
            (
                "--binding", "C:/outside/runtime_bundle.local.json",
                "--target", "project-generator", "--",
                "--validate-config-only", "--source-stage-index",
                "C:/controlled/stage15.local.json",
            )
        )
        self.assertEqual(selected.name, "runtime_bundle.local.json")
        self.assertEqual(
            arguments,
            (
                "--validate-config-only", "--source-stage-index",
                "C:/controlled/stage15.local.json",
            ),
        )
        for argv in (
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "project-generator", "--", "--mode", "preview"),
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "hero", "--", "--validate-config-only"),
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "project-generator", "--", "--validate-config-only", "--preflight-only"),
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "project-generator", "--", "--source-stage-index", "C:/controlled/stage15.local.json", "--validate-config-only"),
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "project-generator", "--", "--validate-config-only", "--source-stage-index"),
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "project-generator", "--", "--validate-config-only", "--source-stage-index", "relative/stage15.local.json"),
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "project-generator", "--", "--validate-config-only", "--source-stage-index", "//server/share/stage15.local.json"),
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "project-generator", "--", "--validate-config-only", "--source-stage-index", "C:/controlled/stage15.local.json", "--preflight-only"),
        ):
            with self.subTest(argv=argv), self.assertRaises(runtime.RuntimeBindingError):
                runtime._parse_public_arguments(argv)

    def test_child_command_has_exact_isolation_flags(self) -> None:
        verified = runtime.VerifiedRuntimeBinding(
            binding_path=Path("C:/outside/runtime_bundle.local.json"),
            binding_sha256="1" * 64,
            practical_root=Path("C:/practical"),
            bundle_root=Path("C:/practical/bundle"),
            python_executable=Path("C:/practical/bundle/python.exe"),
            application_site_root=Path("C:/application/site-packages"),
            application_manifest=Path("C:/application/evidence/manifest.json"),
            application_packages=(),
        )
        command = runtime._child_command(verified)
        self.assertEqual(command[1:5], ["-I", "-S", "-E", "-B"])
        self.assertEqual(command[-4:], ["--target", "project-generator", "--", "--validate-config-only"])
        staged = runtime._child_command(
            verified,
            (
                "--validate-config-only", "--source-stage-index",
                "C:/controlled/stage15.local.json",
            ),
        )
        self.assertEqual(
            staged[-6:],
            [
                "--target", "project-generator", "--",
                "--validate-config-only", "--source-stage-index",
                "C:/controlled/stage15.local.json",
            ],
        )

    def test_child_parser_revalidates_the_exact_stage_envelope(self) -> None:
        parsed = runtime._parse_child_arguments(
            (
                "--internal-child", "--binding", "C:/outside/runtime_bundle.local.json",
                "--binding-sha256", "1" * 64, "--target", "project-generator", "--",
                "--validate-config-only", "--source-stage-index",
                "C:/controlled/stage15.local.json",
            )
        )
        self.assertEqual(parsed[2][1], "--source-stage-index")
        for tail in (
            ("--validate-config-only", "--source-stage-index", "relative/stage15.local.json"),
            ("--validate-config-only", "--source-stage-index", "C:/controlled/stage15.local.json", "--debug"),
        ):
            with self.subTest(tail=tail), self.assertRaises(runtime.RuntimeBindingError):
                runtime._parse_child_arguments(
                    (
                        "--internal-child", "--binding", "C:/outside/runtime_bundle.local.json",
                        "--binding-sha256", "1" * 64, "--target", "project-generator", "--",
                        *tail,
                    )
                )

    def test_public_stage_launch_verifies_bundle_before_child(self) -> None:
        verified = runtime.VerifiedRuntimeBinding(
            binding_path=Path("C:/outside/runtime_bundle.local.json"),
            binding_sha256="1" * 64,
            practical_root=Path("C:/practical"),
            bundle_root=Path("C:/practical/bundle"),
            python_executable=Path("C:/practical/bundle/python.exe"),
            application_site_root=Path("C:/application/site-packages"),
            application_manifest=Path("C:/application/evidence/manifest.json"),
            application_packages=(),
        )
        events: list[str] = []

        def verify(*_args, **_kwargs):
            events.append("verify_binding")
            return verified

        result = {
            "status": "PASS_NO_WRITE_CONFIG_VALIDATION",
            "target": "project-generator",
            "python": "3.13.15",
            "modules": {
                "numpy": "2.3.5",
                "opencv-python-headless": "4.14.0.94",
            },
            "isolated_flags": ["-I", "-S", "-E", "-B"],
            "real_sources_used": False,
            "outputs_written": False,
            "execution_unlocked": False,
            "source_stage": {
                "status": "PASS_NO_DECODE_NO_RENDER",
                "artworks": 15,
                "outputs": 240,
            },
            "registry_readiness": {
                "status": "READY",
                "product_id_present": True,
                "passport_id_present": True,
                "size_variants": 6,
                "required_size_variants": 6,
                "sku_ids": 6,
                "required_sku_ids": 6,
                "variant_codes": 6,
                "required_variant_codes": 6,
                "verified_skus": 6,
                "required_verified_skus": 6,
                "verified_passport_links": 6,
                "required_verified_passport_links": 6,
                "shared_package_contents_verified": True,
            },
            "registry_registration": {
                "status": "COMPLETED",
                "artwork_id": "1042",
                "product_records_required": 1,
                "passport_records_required": 1,
                "sku_records_required": 6,
                "canonical_sizes": [
                    "28×35",
                    "35×44",
                    "44×55",
                    "55×70",
                    "80×100",
                    "100×120",
                ],
                "corporate_identifiers_required": 8,
                "corporate_identifiers_allocated": 8,
                "variant_codes_required": 6,
                "variant_codes_allocated": 6,
                "unresolved_authoritative_input_count": 0,
                "authorized_create_event_present": True,
                "registry_write_allowed": False,
            },
            "manual_visual_qa": {
                "status": "PILOT_PASS_BATCH_BLOCKED",
                "artwork_id": "1042",
                "preview_receipt_sha256": (
                    "614ae688027d86b876fa354ed12c463b7752b5ecb907a5e1b8c5b78e117f6e69"
                ),
                "reviewed_slides": 11,
                "required_slides": 11,
                "blocker_count": 1,
                "pilot_visual_ready": True,
                "batch_visual_qa_complete": False,
                "configuration_changes_applied": True,
            },
            "controlled_stages": {
                "status": "BLOCKED",
                "ready_stage_count": 0,
                "required_stage_count": 3,
                "source_ready_artwork_count": 15,
                "required_artwork_count": 15,
                "source_use_authority_ready_artwork_count": 15,
                "technical_signature_verified_artwork_count": 0,
                "registry_ready_artwork_count": 15,
                "manual_visual_ready_artwork_count": 1,
                "stage_artwork_counts": [1, 5, 15],
                "stage_output_counts": [16, 80, 240],
            },
        }

        def launch(*_args, **_kwargs):
            events.append("subprocess")
            return mock.Mock(
                returncode=0,
                stderr=b"",
                stdout=json.dumps(
                    result, ensure_ascii=True, sort_keys=True, separators=(",", ":")
                ).encode("ascii"),
            )

        with (
            mock.patch.object(runtime, "verify_binding", side_effect=verify),
            mock.patch.object(runtime, "_minimal_environment", return_value={}),
            mock.patch.object(runtime.subprocess, "run", side_effect=launch),
            mock.patch("builtins.print"),
        ):
            self.assertEqual(
                runtime._run_public(
                    (
                        "--binding", "C:/outside/runtime_bundle.local.json",
                        "--target", "project-generator", "--",
                        "--validate-config-only", "--source-stage-index",
                        "C:/controlled/stage15.local.json",
                    )
                ),
                0,
            )
        self.assertEqual(events, ["verify_binding", "subprocess"])

    def test_launcher_is_standard_library_and_has_no_install_or_unlock(self) -> None:
        source = ENTRY.read_text(encoding="utf-8-sig")
        tree = ast.parse(source, filename=str(ENTRY))
        imports = {
            alias.name.split(".", 1)[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.Import)
            for alias in node.names
        }
        imports.update(
            node.module.split(".", 1)[0]
            for node in ast.walk(tree)
            if isinstance(node, ast.ImportFrom) and node.module
        )
        self.assertTrue(imports.isdisjoint({"cv2", "numpy", "PIL", "openpyxl", "pip"}))
        self.assertNotIn("subprocess.check_call", source)
        self.assertNotIn("render_execution_allowed=True", source)
        self.assertNotIn("release_execution_allowed=True", source)
        self.assertNotIn("enforce_stabilization_execution_lock =", source)

    def test_public_module_is_parseable_and_exports_verifier(self) -> None:
        ast.parse(PUBLIC.read_text(encoding="utf-8-sig"), filename=str(PUBLIC))
        self.assertIn("verify_binding", PUBLIC.read_text(encoding="utf-8-sig"))


if __name__ == "__main__":
    unittest.main()
