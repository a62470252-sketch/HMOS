from __future__ import annotations

import ast
from pathlib import Path
import unittest


GENERATOR_ROOT = Path(__file__).resolve().parents[1]
PACKAGE = GENERATOR_ROOT / "runtime" / "phase27_supervisor_wal"
TESTS = tuple(sorted((GENERATOR_ROOT / "tests").glob("test_phase27_*.py")))
FORBIDDEN_IMPORT_ROOTS = {
    "ctypes", "http", "importlib", "marshal", "os", "pathlib", "pickle",
    "requests", "runpy", "shelve", "socket", "subprocess", "urllib", "yaml",
}
FORBIDDEN_CALLS = {
    "WinDLL", "CDLL", "Popen", "run", "urlopen", "urlretrieve", "extract",
    "extractall", "open", "eval", "exec", "compile", "asdict", "fspath",
}
OPERATIONAL_FUNCTIONS = {
    "execute_cleanup", "emergency_close_last_job_handle", "seal_after_cleanup",
    "open_recovery_vault", "read_raw_recovery_material",
    "write_raw_recovery_material", "create_supervisor", "create_helper",
    "create_or_assign_job", "send_protocol_frame", "scan_startup_state",
    "recover_active_attempt", "quarantine_invalid_state", "persist_record",
    "publish_generation", "launch_guardian", "start_recovery_only_supervisor",
    "reopen_target", "inspect_residuals", "acquire_recovery_lease",
    "generate_attempt_identity", "issue_capability", "mutate_profile",
    "mutate_acl", "mutate_filesystem", "launch_process", "create_job",
    "perform_network_action", "extract_archive", "access_private_input",
    "append_and_flush_record", "authenticate_chain", "verify_terminal_checksum",
    "encode_fixed_frame",
}


def fixed_fail(node: ast.stmt) -> bool:
    return (
        isinstance(node, ast.Expr)
        and isinstance(node.value, ast.Call)
        and isinstance(node.value.func, ast.Attribute)
        and node.value.func.attr == "fail"
        and len(node.value.args) == 1
        and isinstance(node.value.args[0], ast.Attribute)
        and node.value.args[0].attr == "PREPARATION_ONLY"
    )


class Phase27AstTests(unittest.TestCase):
    def test_exact_scope_parses(self):
        paths = tuple(sorted(PACKAGE.glob("*.py"))) + TESTS
        self.assertGreaterEqual(len(paths), 20)
        for path in paths:
            with self.subTest(path=path.name):
                ast.parse(path.read_text(encoding="utf-8"))

    def test_no_forbidden_runtime_import_or_call(self):
        violations = []
        for path in sorted(PACKAGE.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        if alias.name.partition(".")[0] in FORBIDDEN_IMPORT_ROOTS:
                            violations.append(f"{path.name}:import:{alias.name}")
                elif isinstance(node, ast.ImportFrom) and node.module:
                    if node.module.partition(".")[0] in FORBIDDEN_IMPORT_ROOTS:
                        violations.append(f"{path.name}:from:{node.module}")
                elif isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
                        violations.append(f"{path.name}:call:{node.func.id}")
                    if isinstance(node.func, ast.Attribute) and node.func.attr in FORBIDDEN_CALLS:
                        violations.append(f"{path.name}:call:{node.func.attr}")
        self.assertEqual(violations, [])

    def test_operational_functions_first_statement_fixed_fail(self):
        found = set()
        for path in sorted(PACKAGE.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in tree.body:
                if isinstance(node, ast.FunctionDef) and node.name in OPERATIONAL_FUNCTIONS:
                    found.add(node.name)
                    self.assertTrue(fixed_fail(node.body[0]), f"{path.name}:{node.name}")
        self.assertEqual(found, OPERATIONAL_FUNCTIONS)

    def test_operational_class_methods_fixed_fail(self):
        classes = {"OperationalSupervisor", "OpaqueCapability"}
        found = set()
        for path in sorted(PACKAGE.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in tree.body:
                if isinstance(node, ast.ClassDef) and node.name in classes:
                    found.add(node.name)
                    for method in (item for item in node.body if isinstance(item, ast.FunctionDef)):
                        if method.name == "__repr__":
                            continue
                        self.assertTrue(fixed_fail(method.body[0]), f"{path.name}:{node.name}.{method.name}")
        self.assertEqual(found, classes)

    def test_no_operational_payload_or_native_file(self):
        names = {path.name.casefold() for path in PACKAGE.rglob("*") if path.is_file()}
        self.assertFalse(any(name.endswith((".exe", ".dll", ".pyd", ".zip", ".whl", ".png", ".payload")) for name in names))
        self.assertFalse(any("operational_worker" in name for name in names))


if __name__ == "__main__":
    unittest.main()
