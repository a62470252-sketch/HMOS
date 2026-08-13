from __future__ import annotations

import ast
import importlib.util
import json
from pathlib import Path
import sys
import unittest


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
        selected = runtime._parse_public_arguments(
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "project-generator", "--", "--validate-config-only")
        )
        self.assertEqual(selected.name, "runtime_bundle.local.json")
        for argv in (
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "project-generator", "--", "--mode", "preview"),
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "hero", "--", "--validate-config-only"),
            ("--binding", "C:/outside/runtime_bundle.local.json", "--target", "project-generator", "--", "--validate-config-only", "--preflight-only"),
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
