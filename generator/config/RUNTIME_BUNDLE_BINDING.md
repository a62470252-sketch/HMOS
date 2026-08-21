# Practical runtime binding

Status: local no-write integration only. It does not unlock rendering,
source-pixel decoding/consumption, Preview, Release, WB activity, publication,
or push.

The interpreter/dependency identity is deliberately separate from
`project.local.json`, which accepts operational project paths only. Copy the
example to the ignored exact name `runtime_bundle.local.json`, replace only the
external application-site placeholders, and select it explicitly with
`--binding` or `HOLSTORY_RUNTIME_BUNDLE_BINDING`.

The frozen Phase 28 practical bundle remains immutable. Pillow, openpyxl, and
the exact `et_xmlfile` closure belong in a second external, frozen site tree.
Its manifest schema is `hmos.generator.application-site-manifest.v1` and must
contain exactly:

- `schema`, `status=FROZEN_APPLICATION_SITE`, `python_abi=cp313-win_amd64`;
- package records (`distribution`, `import_name`, exact `version`) for Pillow,
  openpyxl, and et_xmlfile;
- `site` with lexicographically sorted regular-file records (`path`, `bytes`, `sha256`) plus
  `file_count`, `total_bytes`, and `tree_sha256`.

The tree SHA-256 hashes each sorted UTF-8 record as
`path + NUL + decimal bytes + NUL + lowercase sha256 + newline`. Keep the
manifest outside the site tree to avoid a circular hash.

No-write invocation:

```powershell
python generator/runtime/runtime_bundle_entry.py --binding C:\ABSOLUTE\LOCAL\runtime_bundle.local.json --target project-generator -- --validate-config-only
```

The accepted all-15 source stage has one additional exact no-write envelope:

```powershell
python generator/runtime/runtime_bundle_entry.py --binding C:\ABSOLUTE\LOCAL\runtime_bundle.local.json --target project-generator -- --validate-config-only --source-stage-index C:\ABSOLUTE\LOCAL\stage15.local.json
```

The stage index must be one absolute local path. Relative, UNC, reordered,
duplicated, missing, or additional target arguments fail closed. The stage
preflight may rehash the already authorized local source preparation, but it
does not decode pixels or pass a source plan to the renderer.

The host and embedded child both verify every bound file. The child requires
the exact embedded Python under `-I -S -E -B`, installs no package, accepts no
global/user import path, verifies dependency origins and versions, and invokes
only the existing generator `--validate-config-only` path or its exact accepted
`--source-stage-index` validation extension.
