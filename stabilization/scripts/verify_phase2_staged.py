#!/usr/bin/env python3
"""Fail closed on unsafe or inconsistent staged Phase 2 content.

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
    ".cfg",
    ".csv",
    ".ini",
    ".md",
    ".mjs",
    ".patch",
    ".ps1",
    ".py",
    ".spec",
    ".svg",
    ".toml",
    ".tsv",
    ".txt",
    ".xml",
    ".yaml",
    ".yml",
}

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
            rb"[\"']?(?:api[_-]?key|access[_-]?token|auth[_-]?token|"
            rb"client[_-]?secret|password)[\"']?\s*[:=]\s*[\"']"
            rb"(?!(?:<REDACTED>|<PLACEHOLDER>|\$\{[A-Z][A-Z0-9_]*\})[\"'])"
            rb"[^\"'\r\n]{8,}[\"']",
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


def parse_staged_changes(raw: bytes) -> list[dict[str, object]]:
    """Parse NUL-delimited name-status output, including delete/rename paths."""

    parts = [part for part in raw.split(b"\0") if part]
    changes: list[dict[str, object]] = []
    index = 0
    while index < len(parts):
        status = parts[index].decode("ascii")
        index += 1
        kind = status[:1]
        if kind in {"R", "C"}:
            if index + 1 >= len(parts):
                raise RuntimeError("malformed staged rename/copy record")
            old_path = parts[index].decode("utf-8")
            new_path = parts[index + 1].decode("utf-8")
            index += 2
            paths = [old_path, new_path]
            content_path = new_path
        else:
            if index >= len(parts):
                raise RuntimeError("malformed staged path record")
            path = parts[index].decode("utf-8")
            index += 1
            paths = [path]
            content_path = None if kind == "D" else path
        changes.append(
            {
                "status": status,
                "kind": kind,
                "paths": paths,
                "content_path": content_path,
            }
        )
    return changes


def staged_changes(base: list[str]) -> list[dict[str, object]]:
    return parse_staged_changes(
        run_git(base, "diff", "--cached", "--name-status", "-z")
    )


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
    normalized = relative_path.lower().replace("\\", "/").lstrip("/")
    posix = PurePosixPath(normalized)
    parts = posix.parts
    name = posix.name
    forbidden_names = {
        "card_approvals.json",
        "config.json",
        "fast_bulk_cache.json",
        "hero_selections.json",
        "product_data.json",
        "project.json",
        "run_log.txt",
        "size_variant_source_cache.json",
    }
    if name == ".env" or (
        name.startswith(".env.") and not name.endswith(".example")
    ):
        return True
    if name in forbidden_names or name.endswith(
        (".pem", ".key", ".p12", ".pfx", ".sqlite", ".sqlite3")
    ):
        return True
    if name.endswith((".local.json", ".local.zip", ".local.7z")):
        return True
    if name.startswith(("secrets.local.", "credentials.local.")):
        return True
    if parts[:2] in {
        ("data", "controlled"),
        ("release", "renders"),
        ("artifacts", "generated"),
    } or parts[:1] == ("outputs",):
        return True
    if parts[:1] != ("generator",):
        return False
    generator_state_directories = {
        ".runtime",
        "input",
        "output",
        "approval_data",
        "debug",
        "generated_masks",
        "qa_baselines",
        "build",
        "dist",
    }
    if any(part in generator_state_directories for part in parts[1:-1]):
        return True
    if any(part.startswith("project_output") for part in parts[1:]):
        return True
    return bool(
        name.endswith(".json")
        and any(marker in name for marker in ("cache", "approvals", "selections"))
    )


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

    changes = staged_changes(base)
    paths = [
        str(change["content_path"])
        for change in changes
        if change["content_path"] is not None
    ]
    all_changed_paths = sorted(
        {
            str(path)
            for change in changes
            for path in change["paths"]
        }
    )
    unsupported_changes = [
        {
            "status": str(change["status"]),
            "paths": [str(path) for path in change["paths"]],
        }
        for change in changes
        if change["kind"] not in {"A", "M"}
    ]
    patterns = compile_secret_patterns()
    secret_hits = {name: 0 for name in patterns}
    secret_hit_paths = {name: [] for name in patterns}
    forbidden_paths: list[str] = []
    json_errors: list[str] = []
    ast_errors: list[dict[str, object]] = []
    text_files_scanned = 0
    sizes: list[tuple[int, str]] = []
    missing_content_paths: list[str] = []

    for relative_path in paths:
        path = worktree / relative_path
        if not path.is_file():
            missing_content_paths.append(relative_path)
            continue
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

    rescue_paths_staged = [
        path for path in all_changed_paths if path.startswith("stabilization/rescue/")
    ]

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
        "staged_changes": len(changes),
        "unsupported_staged_changes": unsupported_changes,
        "missing_staged_content_paths": missing_content_paths,
        "status": status,
        "text_files_scanned": text_files_scanned,
        "secret_pattern_file_hits": secret_hits,
        "secret_pattern_file_paths": secret_hit_paths,
        "forbidden_live_paths": len(forbidden_paths),
        "json_errors": len(json_errors),
        "python_ast_errors": ast_errors,
        "rescue_paths_staged": rescue_paths_staged,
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
            not unsupported_changes,
            not missing_content_paths,
            status["unstaged"] == 0,
            status["untracked"] == 0,
            not any(secret_hits.values()),
            not forbidden_paths,
            not json_errors,
            not ast_errors,
            not rescue_paths_staged,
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
