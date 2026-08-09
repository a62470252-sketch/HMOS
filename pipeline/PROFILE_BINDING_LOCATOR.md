# Profile binding local locator contract

Status: candidate; real apply remains blocked.

`source_locator.example.json` is tracked and contains placeholders only.
Copy it locally to `source_locator.local.json`, replace every placeholder,
and keep that local file untracked under the existing root `.gitignore` rule
`**/source_locator.local.json`. Select it explicitly with either:

- `--locator <LOCAL_FILE>`; or
- the single named environment variable `HMOS_BINDING_LOCATOR`.

The selected file must retain the exact ignored filename
`source_locator.local.json`; arbitrary config filenames are rejected.

CLI selection takes precedence over the named environment variable. There is no
implicit locator filename and the program does not enumerate the environment.

The locator stores filesystem addresses only. It cannot add or replace artworks,
profiles, formats, sizes, seller articles, WB articles, barcodes, or other accepted
facts in `selected_15_format_size_wb_matrix_v1.0.json`. Source workbook locations
are used only to validate that the accepted matrix still matches its authoritative
local evidence.

The matrix path is not configurable. Production validation accepts only the
canonical sibling filename pinned in code by SHA-256 plus document type, status,
and version. A changed matrix therefore requires a reviewed code and decision
update rather than a local locator override.

`profiles_root` must be a child of `profile_staging_root` and must resolve outside
the canonical tracked repository. The staging root must be dedicated, must not
overlap either the repository or authoritative source tree in either direction,
must not be a filesystem root, and must contain a local marker named
`.hmos-local-profile-staging-root` with the exact UTF-8 line
`HMOS LOCAL PROFILE STAGING ONLY`. Planned local profile files are operational,
ignored/external state and must never be committed. `project.json` necessarily
stores its local repository root for the external profile runtime. The generated
runner is a static stabilization BLOCKED stub and does not read that file or
derive/import an executable generator runtime.

Errors and CLI summaries expose field names, lifecycle states, and aggregate
counts only. They do not print locator paths, seller articles, workbook values, or
configuration contents.

The no-write planner validates every matrix-targeted profile and computes all
candidate file contents in memory. The coordinated same-filesystem transaction
engine is exercisable only through its synthetic-test capability. Production main,
the legacy apply helper, and direct transaction commit remain locked pending a
later explicit acceptance decision.

The planned product bytes also carry the Phase 4 generator binding contract,
accepted matrix SHA-256, Group Profile, exact format/orientation, and integer
physical width/height for every size variant. These facts can be validated by
the active generator without reading the source workbooks again.

`run_profile_preview.py` and the historical renderer override are not active
adapters. Their planned forms are technical BLOCKED stubs: they do not read a
profile JSON file, resolve a local path, import Hero/OpenCV, or call the
renderer. A later executable runner requires its own reviewed unlock.
