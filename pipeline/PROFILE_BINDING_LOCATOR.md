# Profile binding local locator contract

Status: user-confirmed WB source-set extension; real apply remains blocked.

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

The current locator contract is version `2.0`. It selects the exact directory
registered as source set `WB_STORE_EXPORT_2026-08-26_07-50` in
`pipeline/recovered_upload_and_photobank_documents_v3.json`. v3 pins and
verifies the unchanged v2/v1 chain and does not replace or copy its upload,
freeze, or working-group sections. It pins all ten WB workbook names, byte
sizes, and SHA-256 identities. Missing, extra,
renamed, resized, or changed XLSX files block the source set before any workbook
row is trusted. Each XLSX is read once into immutable bytes; its byte count and
SHA-256 are checked against those bytes, and openpyxl parses those same bytes
through `BytesIO`. The late WB exports use full-workbook mode because a stale
worksheet dimension can truncate streaming iteration at 1,000 rows even when
the workbook contains 5,000 product rows. The separately hash-pinned upload
catalogs use streaming mode; their per-file and global row counts are still
checked against the registered source index. No workbook is saved.

Both source roles use the exact `Товары` layout: header row `3`, validated
instruction row `4`, and first product row `5`. Upload catalogs must expose
`Артикул продавца`, `Артикул WB`, and `Баркоды`; WB exports must expose
`Артикул продавца`, `Артикул WB`, and `Баркод`. The instruction row is never a
product, and a missing/duplicate/changed header, instruction, first-data row,
or registered row count blocks the workbook. Identity cells are read with
their cell types: seller article and barcode must remain text, while only a
non-negative, safe-range integer WB article in Excel `General` format may be
converted to its decimal string. Floats, scientific/unsafe numbers and
format-driven identifiers fail closed instead of losing precision or leading
zeros.

Legacy version `1.0`, which selects one `wb_export_file`, remains readable
only for reproducing the accepted baseline. It does not gain multi-file behavior
silently.

The locator stores filesystem addresses only. It cannot add or replace artworks,
profiles, formats, sizes, or seller articles. The upload Excel set remains the
authority for those facts. The registered WB source set may extend the accepted
matrix only with an already assigned `Артикул WB` and `Баркод`, joined by an
exact-first seller-article rule. When no exact source value exists, one unique
symbol-equivalent link may ignore separators and the `х` / `x` / `×`
variants. The exact source and target spellings remain distinct provenance.
Other letter case remains significant and Unicode compatibility normalization
is not applied. Before any fallback is possible, the adapter verifies and reads
all 16 hash-pinned upload-plan workbooks and all ten hash-pinned WB workbooks.
More than one source or target for that comparison key anywhere in those full
sets blocks the link. A duplicate seller article, WB article, barcode, partial
pair, or conflict with an accepted identity also blocks it before filtering to
the current 90 variants.

The owner-approved management fields are registered in v3, but this adapter
still consumes only seller article, WB article and barcode. `КИЗ` and `Цена`
remain in the exact upload catalogs; price is dated to its source file. No
nonidentity value enters Product Data or Approved Registry through this
contract. HMOS-owned group, name, brand, description, photo/video, color, SEO
and classification fields are not imported from the store export. The owner
confirmed `Высота предмета = 1 см` and `Высота упаковки = 2 см`, and both
occur in all `26,055` original upload-catalog rows. The late export conflicts
on item height for `981` planned rows (`44` in `976`, `40` in `5`); those
conflicting late values must not enter a later field-binding contract.

Existing exact Registry `sku_id` and `variant_code` pairs are preserved by the
same exact seller-article identity whether or not that variant currently has a
WB article. This adapter does not create or alter Registry identities.

The matrix path and the WB extension-index path are not configurable. Production
validation accepts only their canonical sibling filenames pinned in code by
SHA-256 and contract metadata. The v1 recovered-document index remains the
separate active authority for its original sections. The old matrix stays
byte-exact as the accepted baseline; current WB identities are merged only in
memory and never erase an accepted pair. The current selected scope resolves
all `90/90` variants by exact article.

Baseline WB provenance resolves through locator `accepted_matrix`, the canonical
accepted-matrix filename, its pinned SHA-256, and the exact matrix record
indices. It never claims the absent locator-2.0 field `wb_export_file`.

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
