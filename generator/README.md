# HeroGenerator active source candidate

Status: `STABILIZATION_CANDIDATE`<br>
Release use: `BLOCKED`

This directory is the reviewed source-only promotion of the rescued
HeroGenerator 9.2.9 candidate. The immutable byte-for-byte evidence remains in
`stabilization/rescue/herogenerator-9.2.9-source/`; never run or edit that
evidence directory.

The active copy deliberately has no real project, visual, product, input, or
output data. Its only enabled command is configuration validation; every render,
Preview, Release, OCR, upload, and mass-generation path fails before reading
local configuration or creating output. Non-empty legacy `size_variant_sources`
are also blocked, so Batch 58/60 data cannot override the accepted
upload-Excel/WB authority.

## Safe configuration contract

The runtime accepts these explicit options:

- `--visual-config PATH` / `HOLSTORY_VISUAL_CONFIG`
- `--project-config PATH` / `HOLSTORY_PROJECT_CONFIG`
- `--project-overlay PATH` / `HOLSTORY_PROJECT_OVERLAY`
- `--product-data PATH` / `HOLSTORY_PRODUCT_DATA`
- `--runtime-root PATH` / `HOLSTORY_RUNTIME_ROOT`

For every setting, CLI takes precedence over the named environment variable,
then the documented default. The application reads only those named variables;
it never enumerates or prints the environment. Reports retain file hashes and
safe source labels, not config contents or local config paths.

Defaults are the reviewed `runtime/config.base.json` and
`runtime/project.base.json`, optional `runtime/project.local.json`,
`runtime/product_data.local.json`, and `runtime/.runtime/`. The base files are
safe deterministic stabilization inputs, not production or all-SKU geometry
authority. Their review boundary is recorded in
`config/BASE_CONFIG_REVIEW.md`. Examples in `config/examples/` remain synthetic
schema examples and are never selected automatically.

The project overlay may change only operational paths: repository root, input,
preview output, and release output. It cannot change slides, geometry,
registries, data authority, release controls, or legacy source adapters.
Input and output paths must stay inside the selected runtime root; the runtime
root itself cannot be the tracked source directory.

## Current test boundary

Run the standard-library checks without rendering:

```powershell
$env:PYTHONDONTWRITEBYTECODE='1'
python -m unittest discover -s generator/tests -v
```

Legacy `.bat` launchers were not promoted because they can install dependencies,
create files, open windows, or invoke OCR. Retained historical operator/version
filenames are governed by `runtime/AGENTS.md` and
`runtime/LEGACY_FILES_QUARANTINE.md`; they are searchable evidence only and
their commands must not be followed. Byte-exact originals remain in immutable
rescue evidence. A renderer smoke test remains blocked until the exact accepted
upload-Excel/WB binding and physical-format adapter are connected, continuous
source-wrap is proven, and OpenCV is available in a controlled runtime. The
no-write binding planner and exact SKU `10+1` planner do not unlock rendering or
package writes.

Publication, Release rendering, WB upload, and mass generation remain blocked.
