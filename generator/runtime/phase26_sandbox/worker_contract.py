"""Validate canonical Phase 25 worker source bytes without executing them."""

from __future__ import annotations

import ast
import hashlib

from . import errors
from . import trusted_contracts


ALLOWED_IMPORT_ROOTS = frozenset({"__future__", "struct", "sys"})
EXPECTED_TOP_LEVEL_FUNCTIONS = (
    "_response",
    "_ready",
    "_fixed_error",
    "_decode_with_modules",
    "_load_native_modules",
    "_exact_descendant",
    "_collect_ready_attestation",
    "_parse_request",
    "prepare_after_imports",
    "finish_after_ack",
    "process_request_with_mocked_modules",
    "_read_exact",
    "_read_frame",
    "main",
)


def validate_phase25_worker_source(source: object) -> str:
    if (
        type(source) is not bytes
        or len(source) != trusted_contracts.PHASE25_WORKER_SIZE_BYTES
        or hashlib.sha256(source).hexdigest()
        != trusted_contracts.PHASE25_WORKER_SHA256
    ):
        errors.fail(errors.WORKER_INVALID)
    try:
        text = source.decode("utf-8", errors="strict")
        tree = ast.parse(text)
    except (UnicodeError, SyntaxError, ValueError):
        errors.fail(errors.WORKER_INVALID)
    imports: set[str] = set()
    functions: list[str] = []
    for node in tree.body:
        if isinstance(node, ast.Import):
            imports.update(alias.name.partition(".")[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            if node.module is None:
                errors.fail(errors.WORKER_INVALID)
            imports.add(node.module.partition(".")[0])
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            functions.append(node.name)
    if (
        imports != ALLOWED_IMPORT_ROOTS
        or tuple(functions) != EXPECTED_TOP_LEVEL_FUNCTIONS
        or "ctypes" in imports
        or "subprocess" in imports
        or "socket" in imports
        or "pathlib" in imports
        or "open(" in text
        or "eval(" in text
        or "exec(" in text
    ):
        errors.fail(errors.WORKER_INVALID)
    return "PASS_CANONICAL_PHASE25_WORKER_SOURCE_INERT_VALIDATION"


def materialize_operational_worker(*_args: object, **_kwargs: object) -> "None":
    errors.fail(errors.PREPARATION_ONLY)
