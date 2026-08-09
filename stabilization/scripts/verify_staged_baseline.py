#!/usr/bin/env python3
"""Fail closed on unsafe or inconsistent staged stabilization content.

The script reports counts and paths needed for repair, but never prints a
matched credential value. It performs no writes and no network operations.
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import subprocess
import sys


TEXT_EXTENSIONS = {
    ".bat",
    ".gitattributes",
    ".gitignore",
    ".json",
    ".md",
    ".mjs",
    ".patch",
    ".ps1",
    ".py",
    ".spec",
    ".svg",
    ".txt",
}

EXPECTED_EVIDENCE_AST_ERROR = (
    "stabilization/rescue/wt-pipeline-20260809/files/component/pipeline/"
    "profile_aware_preflight_engine_candidate_v0_1.py"
)


def compile_secret_patterns() -> dict[str, re.Pattern[bytes]]:
    # Prefixes are split so this scanner does not flag its own source.
    return {
        "private_key": re.compile(
            b"-----BEGIN " + rb"(?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
            re.IGNORECASE,
        ),
        "aws_access_key": re.compile(rb"\b" + b"AK" + rb"IA[0-9A-Z]{16}\b"),
        "github_token": re.compile(
            rb"\b" + b"gh" + rb"[pousr]_[A-Za-z0-9_]{20,}\b"
        ),
        "openai_key": re.compile(
            rb"\b" + b"s" + b"k" + rb"-[A-Za-z0-9_-]{20,}\b"
        ),
        "google_api_key": re.compile(
            rb"\b" + b"AI" + b"za" + rb"[0-9A-Za-z_-]{30,}\b"
        ),
        "slack_token": re.compile(
            rb"\b" + b"xo" + rb"x[baprs]-[A-Za-z0-9-]{20,}\b"
        ),
        "credential_url": re.compile(rb"https?://[^\s/:]+:[^\s/@]+@"),
        "literal_secret_assignment": re.compile(
            rb"(?:api[_-]?key|access[_-]?token|auth[_-]?token|"
            rb"client[_-]?secret|password)\s*[:=]\s*[\"'][^\"']{8,}[\"']",
            re.IGNORECASE,
        ),
    }


def git_base(git: str, worktree: Path, main_repository: Path) -> list[str]:
    return [
        git,
        "-c",
        f"safe.directory={main_repository.as_posix()}",
        "-c",
        f"safe.directory={worktree.as_posix()}",
        "-C",
        str(worktree),
    ]


def run_git(base: list[str], *args: str, check: bool = True) -> bytes:
    completed = subprocess.run(
        [*base, *args],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if check and completed.returncode != 0:
        raise RuntimeError(
            f"git {' '.join(args)} failed with exit code {completed.returncode}"
        )
    return completed.stdout


def staged_paths(base: list[str]) -> list[str]:
    raw = run_git(
        base,
        "diff",
        "--cached",
        "--name-only",
        "-z",
        "--diff-filter=AM",
    )
    return [part.decode("utf-8") for part in raw.split(b"\0") if part]


def status_counts(base: list[str]) -> dict[str, int]:
    records = [part for part in run_git(base, "status", "--porcelain=v1", "-z").split(b"\0") if part]
    staged = 0
    unstaged = 0
    untracked = 0
    for record in records:
        code = record[:2]
        if code == b"??":
            untracked += 1
            continue
        if code[:1] != b" ":
            staged += 1
        if code[1:2] != b" ":
            unstaged += 1
    return {
        "records": len(records),
        "staged": staged,
        "unstaged": unstaged,
        "untracked": untracked,
    }


def is_forbidden_live_path(relative_path: str) -> bool:
    normalized = "/" + relative_path.lower().replace("\\", "/")
    name = PurePosixPath(normalized).name
    forbidden_names = {
        ".env",
        "card_approvals.json",
        "config.json",
        "fast_bulk_cache.json",
        "hero_selections.json",
        "product_data.json",
        "project.json",
        "run_log.txt",
        "size_variant_source_cache.json",
    }
    if name in forbidden_names or name.endswith((".pem", ".p12", ".pfx")):
        return True
    return "/input/" in normalized or "project_output" in normalized


def git_blob_oid(data: bytes) -> str:
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def rescue_index_mismatches(base: list[str], worktree: Path) -> list[str]:
    records = [
        part
        for part in run_git(base, "ls-files", "-s", "-z", "--", "stabilization/rescue").split(b"\0")
        if part
    ]
    mismatches: list[str] = []
    for record in records:
        metadata, raw_path = record.split(b"\t", 1)
        index_oid = metadata.split()[1].decode("ascii")
        relative_path = raw_path.decode("utf-8")
        if git_blob_oid((worktree / relative_path).read_bytes()) != index_oid:
            mismatches.append(relative_path)
    return mismatches


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--worktree", type=Path, required=True)
    parser.add_argument("--main-repository", type=Path, required=True)
    args = parser.parse_args()

    worktree = args.worktree.resolve()
    main_repository = args.main_repository.resolve()
    git = shutil.which("git")
    if not git:
        raise RuntimeError("git executable was not found")
    base = git_base(git, worktree, main_repository)

    paths = staged_paths(base)
    patterns = compile_secret_patterns()
    secret_hits = {name: 0 for name in patterns}
    secret_hit_paths = {name: [] for name in patterns}
    forbidden_paths: list[str] = []
    json_errors: list[str] = []
    ast_errors: list[dict[str, object]] = []
    text_files_scanned = 0
    sizes: list[tuple[int, str]] = []

    for relative_path in paths:
        path = worktree / relative_path
        size = path.stat().st_size
        sizes.append((size, relative_path))
        if is_forbidden_live_path(relative_path):
            forbidden_paths.append(relative_path)

        suffix = path.suffix.lower()
        if suffix in TEXT_EXTENSIONS or path.name in {".gitignore", ".gitattributes"}:
            data = path.read_bytes()
            text_files_scanned += 1
            for name, pattern in patterns.items():
                if pattern.search(data):
                    secret_hits[name] += 1
                    secret_hit_paths[name].append(relative_path)

        if suffix == ".json":
            try:
                json.loads(path.read_text(encoding="utf-8-sig"))
            except (OSError, UnicodeError, json.JSONDecodeError) as exc:
                json_errors.append(f"{relative_path}: {type(exc).__name__}")

        if suffix == ".py":
            try:
                ast.parse(path.read_text(encoding="utf-8-sig"), filename=relative_path)
            except (OSError, UnicodeError, SyntaxError) as exc:
                ast_errors.append(
                    {
                        "path": relative_path,
                        "type": type(exc).__name__,
                        "line": getattr(exc, "lineno", None),
                    }
                )

    unexpected_ast_errors = [
        item for item in ast_errors if item["path"] != EXPECTED_EVIDENCE_AST_ERROR
    ]
    expected_ast_error_present = any(
        item["path"] == EXPECTED_EVIDENCE_AST_ERROR for item in ast_errors
    )

    rescue_mismatches = rescue_index_mismatches(base, worktree)
    diff_check = subprocess.run(
        [
            *base,
            "diff",
            "--cached",
            "--check",
            "--",
            ".",
            ":(exclude)stabilization/rescue/**",
        ],
        check=False,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    status = status_counts(base)
    sizes.sort(reverse=True)

    summary = {
        "staged_files": len(paths),
        "status": status,
        "text_files_scanned": text_files_scanned,
        "secret_pattern_file_hits": secret_hits,
        "secret_pattern_file_paths": secret_hit_paths,
        "forbidden_live_paths": len(forbidden_paths),
        "json_errors": len(json_errors),
        "python_ast_errors": ast_errors,
        "unexpected_python_ast_errors": len(unexpected_ast_errors),
        "expected_evidence_ast_error_present": expected_ast_error_present,
        "rescue_raw_blob_mismatches": len(rescue_mismatches),
        "active_diff_check_errors": len(diff_check.stdout.splitlines()),
        "files_over_100_mib": sum(1 for size, _ in sizes if size > 100 * 1024 * 1024),
        "largest_file": {
            "path": sizes[0][1] if sizes else None,
            "bytes": sizes[0][0] if sizes else 0,
        },
        "total_worktree_bytes": sum(size for size, _ in sizes),
        "values_printed": False,
    }

    ok = all(
        [
            bool(paths),
            status["unstaged"] == 0,
            status["untracked"] == 0,
            not any(secret_hits.values()),
            not forbidden_paths,
            not json_errors,
            not unexpected_ast_errors,
            expected_ast_error_present,
            not rescue_mismatches,
            diff_check.returncode == 0,
            summary["files_over_100_mib"] == 0,
        ]
    )
    summary["result"] = "PASS" if ok else "FAIL"
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
