# Generator configuration examples

All JSON files in `examples/` contain synthetic values or placeholders only.
They document shape and types; they are not selected by the application and
must not be renamed into production base files without a separate review.

Real controlled product data belongs in ignored local files. Never commit API
keys, tokens, passwords, cookies, connection strings, real `.env` files, WB
exports, upload workbooks, seller articles, barcodes, or local source paths.

The active stabilization split is:

- reviewed tracked `../runtime/config.base.json`: deterministic renderer defaults,
  explicitly not all-SKU geometry authority;
- reviewed tracked `../runtime/project.base.json`: card layouts and current
  safety contract, with
  `size_variant_sources: []`;
- ignored `project.local.json`: operational paths only;
- ignored `product_data.local.json`: controlled local product facts;
- ignored `.runtime/`: inputs, caches, approvals, diagnostics and outputs.

The review and provenance boundary is recorded in `BASE_CONFIG_REVIEW.md`.
These base files make no claim of render, visual-QA, or Release approval.
Examples never authorize Release or real-data execution.
