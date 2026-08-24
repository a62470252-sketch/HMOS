# Decision: permit one controlled Stage 1 Media Master run for Artwork 1042

Date: 2026-08-23

Status: `USER_CONFIRMED`

## Direct user authority

The user explicitly authorizes one controlled `SOURCE_PREP_1` execution for
exact Artwork `1042` across all six accepted vertical sizes. The run may
revalidate the exact approved source at point of use, read and decode its
pixels, and create one local set of exactly `16` Media Master PNG files for
manual visual inspection:

- ten shared outputs: `01`, `02`, `03`, `04`, `05`, `07`, `08`, `09`, `10`,
  and `11`;
- six exact-size outputs: `06-28x35`, `06-35x44`, `06-44x55`, `06-55x70`,
  `06-80x100`, and `06-100x120`.

This is a new controlled-stage capability, not Preview attempt `8`. The seven
completed Preview capabilities and their outputs remain immutable historical
evidence and are not reused.

## Exact current inputs

The one-shot preparation must fail closed unless it binds the current accepted
bytes:

- source-stage index SHA-256
  `93db38b353fcd3fc5df840bade6ae01317baa85434b477c83ef4b5a60824c4dd`;
- Product Data SHA-256
  `4058c3f434688f9424aefa688bb98f4239be5ad3bdfbcf8a94c94f4c49bd2089`;
- source-preparation receipt v3 SHA-256
  `6af7c9794b5be9d512cc2eae89c54ef7871682c44df6ff055376952775e88001`;
- source-use authority v2 SHA-256
  `d2ba6137771d137120e06da634caa2f33637dada37eeca30712ebaceedb810ef`;
- Registry-to-stage result SHA-256
  `283711bb027ec8fa67871a7a470fe71597d93f27b50f9c74ac94050592414962`;
- Approved Registry SHA-256
  `bc398436756468dfef25f039df7373e063c1fa02e83bdeda7c36d8c8f0d816ba`;
- controlled-readiness v13 SHA-256
  `021f75dbca1c0908ff9d9ec5f166be99fe9d376cdb7c07e8ff18c2600059f83b`;
- exact Artwork `1042` shared master SHA-256
  `b65191f5e57723e0f3d498dcad3f454bb07b180d40a10ed5300fbdc9bf82c637`.

The final one-shot wrapper must additionally bind the exact active project,
generator, runtime lock, slide assets and decision bytes after the narrow
implementation is complete. Changed bytes do not inherit this permission.

## Execution envelope

The run must:

1. use the existing exact frozen isolated runtime;
2. run sequentially with fast workers disabled;
3. consume a dedicated Stage 1 marker before the first rendered file;
4. revalidate the exact stage, Product/Passport/SKU/Variant links, source route,
   policy fingerprints and shared source bytes at point of use;
5. write only the dedicated ignored Stage 1 runtime root, its `16` watermarked
   Media Master PNG files, one consumed marker and one path-free receipt;
6. finalize the marker only after exact output-count, output-ID, image-format,
   dimension and hash verification.

Desktop JPG, mobile export, contact-sheet, OCR, approval-server, cache, batch
report and Release-package output are outside this exact Media Master run.

## Prohibited actions

Another Artwork, another controlled run, fast workers, WB actions, Release,
publication, network upload, Git push and Registry mutation remain prohibited.
The run does not approve its own visual result. All `16` files require manual
visual inspection before Stage 1 may be recorded as visually passed or before
Stage 5 can be considered.

This decision supersedes only the `POINT_OF_USE_REVERIFICATION_REQUIRED` and
`EXECUTION_AUTHORITY_ABSENT` blockers for this one exact Stage 1 run. It does
not alter the batch visual-QA blocker or any later-stage/external-action gate.
