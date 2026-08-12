from __future__ import annotations

import ast
import hashlib
from pathlib import Path
import unittest

from generator.runtime.phase26_sandbox import errors
from generator.runtime.phase26_sandbox import native_backend
from generator.runtime.phase26_sandbox import trusted_contracts
from generator.runtime.phase26_sandbox import worker_contract


TEST_FILE = Path(__file__).resolve()
GENERATOR_ROOT = TEST_FILE.parents[1]


def _is_authoritative_repository(candidate: Path) -> bool:
    return (
        (candidate / "START_HERE.md").is_file()
        and (candidate / "generator").is_dir()
        and (
            candidate / trusted_contracts.PHASE25_WORKER_RELATIVE_PATH
        ).is_file()
        and (
            candidate / trusted_contracts.PHASE25_TRUSTED_PINS_RELATIVE_PATH
        ).is_file()
    )


def _find_authoritative_repository() -> Path:
    for ancestor in TEST_FILE.parents:
        if _is_authoritative_repository(ancestor):
            return ancestor
    canonical_name = "HMOS_" + "STABILIZATION"
    for ancestor in TEST_FILE.parents:
        candidate = ancestor / canonical_name
        if _is_authoritative_repository(candidate):
            return candidate
    raise RuntimeError("P26_CANONICAL_PHASE25_BASE_UNAVAILABLE")


CANONICAL_ROOT = _find_authoritative_repository()
PHASE25_WORKER = CANONICAL_ROOT / trusted_contracts.PHASE25_WORKER_RELATIVE_PATH
PHASE25_TRUSTED_PINS = (
    CANONICAL_ROOT / trusted_contracts.PHASE25_TRUSTED_PINS_RELATIVE_PATH
)


class WorkerAndLockTests(unittest.TestCase):
    def test_authoritative_repository_is_marker_and_module_validated(self):
        self.assertTrue((CANONICAL_ROOT / "START_HERE.md").is_file())
        self.assertTrue((CANONICAL_ROOT / "generator").is_dir())
        self.assertTrue(PHASE25_WORKER.is_file())
        self.assertTrue(PHASE25_TRUSTED_PINS.is_file())

    def test_exact_phase25_worker_source_is_inertly_validated(self):
        source = PHASE25_WORKER.read_bytes()
        self.assertEqual(len(source), 11_230)
        self.assertEqual(hashlib.sha256(source).hexdigest(), trusted_contracts.PHASE25_WORKER_SHA256)
        self.assertEqual(worker_contract.validate_phase25_worker_source(source), "PASS_CANONICAL_PHASE25_WORKER_SOURCE_INERT_VALIDATION")

    def test_modified_worker_source_rejected(self):
        source = bytearray(PHASE25_WORKER.read_bytes())
        source[-1] ^= 1
        with self.assertRaisesRegex(errors.Phase26PreparationError, errors.WORKER_INVALID):
            worker_contract.validate_phase25_worker_source(bytes(source))

    def test_phase25_trusted_pins_source_is_exact_immutable_base(self):
        source = PHASE25_TRUSTED_PINS.read_bytes()
        self.assertEqual(len(source), trusted_contracts.PHASE25_TRUSTED_PINS_SIZE_BYTES)
        self.assertEqual(
            hashlib.sha256(source).hexdigest(),
            trusted_contracts.PHASE25_TRUSTED_PINS_SHA256,
        )

    def test_no_operational_worker_materialization(self):
        with self.assertRaisesRegex(errors.Phase26PreparationError, errors.PREPARATION_ONLY):
            worker_contract.materialize_operational_worker(
                callback=lambda: self.fail("callback must not execute")
            )

    def test_all_module_operational_functions_fixed_fail_before_callback(self):
        functions = (
            native_backend.bind_native_api,
            native_backend.acquire_exact_artifacts,
            native_backend.extract_or_build_bundle,
            native_backend.create_or_delete_profile,
            native_backend.apply_or_restore_acl,
            native_backend.create_or_control_process,
        )
        for function in functions:
            with self.subTest(function=function.__name__):
                with self.assertRaisesRegex(errors.Phase26PreparationError, errors.PREPARATION_ONLY):
                    function(callback=lambda: self.fail("callback must not execute"))

    def test_native_backend_constructor_is_locked(self):
        with self.assertRaisesRegex(errors.Phase26PreparationError, errors.PREPARATION_ONLY):
            native_backend.NativeBackend(callback=lambda: self.fail("must not execute"))

    def test_object_new_cannot_bypass_method_locks(self):
        bypass = object.__new__(native_backend.NativeBackend)
        for method_name in ("load_libraries", "create_profile", "mutate_acl", "launch", "cleanup"):
            with self.subTest(method=method_name):
                with self.assertRaisesRegex(errors.Phase26PreparationError, errors.PREPARATION_ONLY):
                    getattr(bypass, method_name)(callback=lambda: self.fail("must not execute"))

    def test_operational_first_statement_ast_gate(self):
        modules = (
            GENERATOR_ROOT / "runtime" / "phase26_sandbox" / "native_backend.py",
            GENERATOR_ROOT / "runtime" / "phase26_sandbox" / "raw_zip.py",
            GENERATOR_ROOT / "runtime" / "phase26_sandbox" / "worker_contract.py",
        )
        operational_names = {
            "bind_native_api",
            "acquire_exact_artifacts",
            "extract_or_build_bundle",
            "create_or_delete_profile",
            "apply_or_restore_acl",
            "create_or_control_process",
            "extract_archive",
            "build_bundle",
            "materialize_operational_worker",
        }
        found: set[str] = set()
        for path in modules:
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in tree.body:
                if isinstance(node, ast.FunctionDef) and node.name in operational_names:
                    found.add(node.name)
                    first = node.body[0]
                    self.assertIsInstance(first, ast.Expr)
                    self.assertIsInstance(first.value, ast.Call)
                    self.assertIsInstance(first.value.func, ast.Attribute)
                    self.assertEqual(first.value.func.attr, "fail")
                    self.assertIsInstance(first.value.args[0], ast.Attribute)
                    self.assertEqual(first.value.args[0].attr, "PREPARATION_ONLY")
        self.assertEqual(found, operational_names)

    def test_native_backend_method_surfaces_first_statement_locked(self):
        path = GENERATOR_ROOT / "runtime" / "phase26_sandbox" / "native_backend.py"
        tree = ast.parse(path.read_text(encoding="utf-8"))
        cls = next(node for node in tree.body if isinstance(node, ast.ClassDef) and node.name == "NativeBackend")
        methods = {node.name: node for node in cls.body if isinstance(node, ast.FunctionDef)}
        self.assertEqual(set(methods), {"__new__", "load_libraries", "create_profile", "mutate_acl", "launch", "cleanup"})
        for node in methods.values():
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and type(first.value.value) is str:
                first = node.body[1]
            self.assertIsInstance(first, ast.Expr)
            self.assertEqual(first.value.func.attr, "fail")
            self.assertEqual(first.value.args[0].attr, "PREPARATION_ONLY")


if __name__ == "__main__":
    unittest.main()
