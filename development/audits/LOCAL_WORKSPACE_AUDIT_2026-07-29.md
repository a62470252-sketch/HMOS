# HMOS Local Workspace Audit

Date: 2026-07-29

Repository: `a62470252-sketch/HMOS`

Scope: read-only comparison of GitHub `main` and the legacy local workspace
`HMOS_RAW HMOS_SORTED`.

## 1. Executive conclusion

GitHub `main` is the canonical unified project.

The legacy local workspace is not a clean clone. It combines:

- an older tracked directory layout;
- canonical and release copies;
- working outputs and validation artifacts;
- dependency trees and browser profiles;
- a large raw Codex recovery archive.

The active HOLSTORY documents are not in conflict. Their Git blob IDs match
between the local commit and GitHub `main`.

The legacy workspace must therefore be retained as an archive/source and must
not be synchronized in place with a broad pull, reset or `git add .`.

## 2. GitHub repository state

- Default branch: `main`
- Visibility: private
- Commits in `main`: 31
- Tracked files: 987
- Logical top-level file size: approximately 148 MB
- GitHub repository disk usage: approximately 77 MB
- Files over 50 MB: 0
- Files over 100 MB: 0
- Merged pull requests: 4
- Open issues: 0
- Releases/tags: none
- GitHub Actions workflows: none
- Root `.gitignore` before this audit: absent

Largest tracked files are the two approved Flowers layout DOCX revisions at
approximately 22.1 MB each. They remain below GitHub's single-file limit.

Exact duplicate blobs account for approximately 9.82 MB of additional logical
size. Most are intentional canonical/evidence copies or verification renders.

## 3. Legacy local workspace state

- Visible non-Git project files scanned: 4,822
- Approximate local size: 5.2 GB
- Files tracked by the legacy local `main`: 192
- Untracked path entries reported by Git: 77,320
- Untracked `node_modules` entries: 72,690
- Temporary `.codex_work` entries: 29,344
- `outputs` entries reported as untracked: 44,300

Largest local-only files:

1. `RECOVERY_Проверить_доступ_к_чату/local_session/rollout-full-original.jsonl`
   — approximately 4.12 GB.
2. `HMOS_Project_Final_After_Changes_20260704_154225.zip`
   — approximately 155.5 MB.
3. Two generated `*.inspect.ndjson` reports
   — approximately 87 MB each.

A same-name/same-size scan found 917 probable duplicate groups and
approximately 184.83 MB of duplicate extra copies outside dependency trees.
This is an estimate, not deletion authorization.

## 4. History and path comparison

Before the safe pull-request integration, the legacy local branch and GitHub
had developed independently.

Current structural comparison:

- common tracked paths: 39;
- local-only tracked paths: 153;
- remote-only tracked paths: 948;
- Git recognizes 153 local files as 100% renames into the current repository
  structure;
- GitHub adds 795 further tracked files.

The principal difference is therefore repository layout and completeness, not
active-document content.

## 5. Verified identical active artifacts

The following local and remote Git blobs match exactly:

- Project Continuity Manifest v1.14;
- Knowledge Index v1.9;
- Production Rules v1.9;
- SEO Standard v1.4;
- Card QA Checklist v1.5;
- HOLSTORY project knowledge README;
- SEO Working Package v0.4;
- WB Filters Recovery Master;
- recovered user/assistant turns.

## 6. Classification

### Canonical on GitHub

- `HOLSTORY_AI_KNOWLEDGE/`
- `docs/`
- `development/`
- `knowledge/`
- `registry/`
- `release/`
- approved files under `outputs/`

### Legacy local source/archive

- `HMOS/`
- `HMOS_v1.0/`
- `HMOS_SORTED/`
- `HMOS_GITHUB_READY/`
- root-level audit and migration workbooks;
- raw recovery attachments and session payloads.

### Reproducible technical material

- `node_modules/`;
- `.codex_work/`;
- `.codex_tmp*/`;
- browser profiles and caches;
- `*.inspect.ndjson`;
- Python caches and temporary files.

These paths must not be committed by default.

## 7. Operating policy

1. Treat GitHub `main` as the authoritative project.
2. Use a new clean clone for all future Codex work.
3. Keep the legacy workspace unchanged until local-only materials have been
   classified.
4. Transfer files from the legacy workspace only through an explicit manifest.
5. Never run `git add .` in the legacy workspace.
6. Never force-push the legacy local `main`.
7. Use a branch and pull request for every canonical update.
8. Do not delete probable duplicates solely from name/size matching.

## 8. Recommended next register

Create a controlled migration register with one row per candidate:

- local path;
- proposed repository path;
- file type and size;
- content hash;
- canonical / evidence / archive / generated / duplicate classification;
- related manifest or authority;
- migration decision;
- destination commit or reason for exclusion.
