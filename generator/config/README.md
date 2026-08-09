# Generator configuration examples

All JSON files in `examples/` contain synthetic values or placeholders only.
They document shape and types; they are not selected by the application and
must not be renamed into production base files without a separate review.

Real controlled product data belongs in ignored local files. Never commit API
keys, tokens, passwords, cookies, connection strings, real `.env` files, WB
exports, upload workbooks, seller articles, barcodes, or local source paths.

The intended future split is:

- reviewed tracked `config.base.json`: complete deterministic visual settings;
- reviewed tracked `project.base.json`: layouts and current authority, with
  `size_variant_sources: []`;
- ignored `project.local.json`: operational paths only;
- ignored `product_data.local.json`: controlled local product facts;
- ignored `.runtime/`: inputs, caches, approvals, diagnostics and outputs.

Examples never authorize Release or real-data execution.
