# Exact SKU 10+1 planner candidate

Status: `CANDIDATE_VALIDATE_PLAN_ONLY_NO_WRITES`

This isolated Phase 3 candidate validates an in-memory package plan. It does not
copy, package, render, create directories, or write a manifest.

The enforced authority contract is:

- shared slides: `01,02,03,04,05,07,08,09,10,11`;
- size-specific slide: exactly one matching `06` per SKU;
- one artwork/profile/format Media Master: 10 shared + 6 exact size variants = 16 assets;
- one exact SKU package: 10 shared + 1 exact size variant = 11 assets;
- exact seller article and size identity, with no trimming, case folding, Unicode
  normalization, separator replacement, prediction, or substitution;
- exact artwork, format, and Group Profile boundaries;
- actual contained local files with verified SHA-256 and source provenance;
- missing or unassigned WB article/barcode/provenance blocks release;
- duplicate identities, path aliases, output collisions, traversal, symlinks,
  missing files, and hash mismatches fail closed.

`exact_sku_10_plus_1_input.example.json` is a schema illustration only. Every
value is a placeholder and it is intentionally not executable as a six-size
Media Master.

Read-only CLI shape:

```text
python exact_sku_10_plus_1_planner_v1.py \
  --input <LOCAL_INPUT_JSON> \
  --asset-root <LOCAL_CONTAINED_ASSET_ROOT> \
  --validate-plan-only
```

Successful CLI output contains only counts, lifecycle status, and a deterministic
manifest SHA-256. It does not print identities or paths. `--copy-packages` is a
reserved negative-control mode and is unconditionally blocked before the input
file is read. Direct calls to `copy_or_package_assets()` hit the same first-line
guard.
