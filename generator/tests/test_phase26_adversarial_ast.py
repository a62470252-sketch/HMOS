from __future__ import annotations

import ast
from pathlib import Path
import unittest


GENERATOR_ROOT = Path(__file__).resolve().parents[1]
PACKAGE = GENERATOR_ROOT / "runtime" / "phase26_sandbox"
PHASE26_TESTS = tuple(sorted((GENERATOR_ROOT / "tests").glob("test_phase26_*.py")))

FORBIDDEN_IMPORT_ROOTS = {
    "ctypes.wintypes",  # only plain ctypes declaration import is expected
    "http",
    "requests",
    "socket",
    "subprocess",
    "urllib.request",
}
FORBIDDEN_CALL_NAMES = {
    "WinDLL",
    "CDLL",
    "Popen",
    "run",
    "urlopen",
    "urlretrieve",
    "extract",
    "extractall",
    "open",
    "eval",
    "exec",
    "compile",
}


class AdversarialAstTests(unittest.TestCase):
    def test_every_phase26_python_file_parses(self):
        paths = tuple(sorted(PACKAGE.glob("*.py"))) + PHASE26_TESTS
        self.assertGreaterEqual(len(paths), 10)
        self.assertEqual(len(paths), len(set(paths)))
        for path in paths:
            with self.subTest(path=path.name):
                ast.parse(path.read_text(encoding="utf-8"))

    def test_no_network_process_or_dll_import(self):
        violations: list[str] = []
        for path in sorted(PACKAGE.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name in FORBIDDEN_IMPORT_ROOTS or alias.name.partition(".")[0] in {"http", "requests", "socket", "subprocess"}:
                            violations.append(path.name)
                elif isinstance(node, ast.ImportFrom) and node.module:
                    if node.module in FORBIDDEN_IMPORT_ROOTS or node.module.partition(".")[0] in {"http", "requests", "socket", "subprocess"}:
                        violations.append(path.name)
        self.assertEqual(violations, [])

    def test_no_dangerous_calls_in_runtime_except_pure_parser_import(self):
        violations: list[str] = []
        for path in sorted(PACKAGE.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                if isinstance(node.func, ast.Name):
                    name = node.func.id
                    if name in FORBIDDEN_CALL_NAMES:
                        violations.append(f"{path.name}:{name}")
                elif isinstance(node.func, ast.Attribute):
                    name = node.func.attr
                    if name in FORBIDDEN_CALL_NAMES - {"compile"}:
                        violations.append(f"{path.name}:{name}")
        self.assertEqual(violations, [])

    def test_no_dynamic_import_or_callback_invocation(self):
        violations: list[str] = []
        for path in sorted(PACKAGE.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    if node.func.id in {"__import__", "callback", "loader", "backend", "sink", "writer"}:
                        violations.append(f"{path.name}:{node.func.id}")
        self.assertEqual(violations, [])

    def test_no_mutable_true_execution_gate_assignments(self):
        violations: list[str] = []
        for path in sorted(PACKAGE.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in tree.body:
                if not isinstance(node, ast.Assign) or len(node.targets) != 1 or not isinstance(node.targets[0], ast.Name):
                    continue
                name = node.targets[0].id
                if any(token in name for token in ("ALLOWED", "ACCEPTED", "IMPLEMENTED")):
                    if isinstance(node.value, ast.Constant) and node.value.value is True:
                        violations.append(f"{path.name}:{name}")
        self.assertEqual(violations, [])

    def test_no_operational_worker_or_payload_files_in_phase26_scope(self):
        scoped_files = tuple(PACKAGE.rglob("*")) + PHASE26_TESTS
        names = {path.name.casefold() for path in scoped_files if path.is_file()}
        self.assertFalse(any("operational_worker" in name for name in names))
        self.assertFalse(any(name.endswith((".exe", ".dll", ".pyd", ".zip", ".whl", ".png")) for name in names))


if __name__ == "__main__":
    unittest.main()
