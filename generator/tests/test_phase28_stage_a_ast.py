from __future__ import annotations

import ast
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "runtime" / "phase28_stage_a"
TESTS = tuple(sorted(Path(__file__).parent.glob("test_phase28_stage_a_*.py")))

FORBIDDEN_IMPORTS = {
    "ctypes",
    "multiprocessing",
    "os",
    "requests",
    "shutil",
    "socket",
    "subprocess",
    "tempfile",
    "threading",
    "urllib.request",
    "zipfile",
}
FORBIDDEN_CALLS = {
    "eval",
    "exec",
    "open",
    "compile",
    "__import__",
    "getattr",
    "setattr",
    "hasattr",
    "input",
}
OPERATIONAL = {"acquire_live", "acquire_and_observe_live", "extract_archive", "extract_or_build"}


def dotted(node: ast.AST) -> str:
    parts: list[str] = []
    while isinstance(node, ast.Attribute):
        parts.append(node.attr)
        node = node.value
    if isinstance(node, ast.Name):
        parts.append(node.id)
    return ".".join(reversed(parts))


class AstGate(unittest.TestCase):
    def test_all_scoped_python_parses(self):
        paths = tuple(sorted(PACKAGE.glob("*.py"))) + TESTS
        self.assertGreaterEqual(len(paths), 10)
        for path in paths:
            with self.subTest(path=path.name):
                ast.parse(path.read_text(encoding="utf-8"))

    def test_runtime_has_no_forbidden_import_or_call(self):
        violations: list[str] = []
        for path in sorted(PACKAGE.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name in FORBIDDEN_IMPORTS:
                            violations.append(f"{path.name}:import:{alias.name}")
                elif isinstance(node, ast.ImportFrom):
                    if node.module in FORBIDDEN_IMPORTS:
                        violations.append(f"{path.name}:from:{node.module}")
                elif isinstance(node, ast.Call):
                    name = dotted(node.func)
                    if name in FORBIDDEN_CALLS or name.endswith(".WinDLL"):
                        violations.append(f"{path.name}:call:{name}")
        self.assertEqual(violations, [])

    def test_operational_functions_first_statement_fixed_fail(self):
        found: set[str] = set()
        for path in sorted(PACKAGE.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name in OPERATIONAL:
                    found.add(node.name)
                    body = node.body
                    if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                        body = body[1:]
                    self.assertTrue(body, node.name)
                    first = body[0]
                    self.assertIsInstance(first, ast.Expr, node.name)
                    self.assertIsInstance(first.value, ast.Call, node.name)
                    self.assertEqual(dotted(first.value.func), "errors.fail", node.name)
        self.assertEqual(found, OPERATIONAL)

    def test_no_callable_callback_or_generic_transport_symbols(self):
        violations: list[str] = []
        for path in sorted(PACKAGE.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    for arg in (*node.args.posonlyargs, *node.args.args, *node.args.kwonlyargs):
                        if arg.arg in {"callback", "loader", "fetcher", "transport", "writer"}:
                            violations.append(f"{path.name}:{node.name}:{arg.arg}")
        self.assertEqual(violations, [])


if __name__ == "__main__":
    unittest.main()
