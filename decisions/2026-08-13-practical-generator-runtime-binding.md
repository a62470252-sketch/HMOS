# Decision: practical generator runtime binding

Date: 2026-08-13
Status: `ACCEPTED` under delegated stabilization autonomy
Implementation state: `INTEGRATED_LOCAL_NO_PUSH`
Execution state: `PASS_NO_WRITE_CONFIG_VALIDATION`
Release effect: none; Release remains `BLOCKED`

## Decision

The practical current-Windows bundle remains immutable and outside the
repository. Runtime selection is not added to `project.local.json` and does
not modify `PATH`, `PYTHONPATH`, `PYTHONHOME`, a system interpreter, or a
user-global site. A separate ignored local file named exactly
`runtime_bundle.local.json` binds the two verified external trees.

The standard-library launcher verifies the complete Phase 28 bundle and a
separate application-site overlay, then starts the exact embedded interpreter
with `-I -S -E -B`. Its only accepted target is
`project-generator --validate-config-only`.

## Exact environment

The Phase 28 base remains CPython `3.13.15`, NumPy `2.3.5`, and
`opencv-python-headless` `4.14.0.94`: `1047` files / `181036134` bytes, tree
SHA-256 `f47895ded71b5de6ffeb29acaadf13d90c2ef7df942c4b515670857336218986`,
manifest SHA-256 `2ddc6526e154b06a2734e68bd807950f97eeeef4a8cec0fd600e08557d31a74d`,
and freeze SHA-256
`d1c8447e190110adca26a82367c91f55baaff22bb64cce123a4825f94cad696f`.

The separate overlay was built without installation from exact official
wheels: Pillow `12.3.0` (`1cca606c...b0bbe8`), openpyxl `3.1.5`
(`5282c12b...79de2`), and et_xmlfile `2.0.0` (`7a91720b...b2caa`). It contains
`326` files / `15681513` bytes, tree SHA-256
`bfd557e6eaa4ab501b57f4534b9735b1c252a609e7e4089342f6a893e2cbba64`,
binding-manifest SHA-256
`a00a3cf8609b98b86517cef9bead586738ba14e262b446d6c07f4dd712661951`,
and freeze SHA-256
`2186ed3e324285f97cd9efa6abde20deffff8c3146456ca0fbf3158b5002ae8d`.

## Result and limits

The exact canonical generator returned `PASS_NO_WRITE_CONFIG_VALIDATION` with
all module origins and versions verified, `outputs_written=false`,
`real_sources_used=false`, and `execution_unlocked=false`. Independent review
returned `P0/P1/P2 = 0/0/0`; the latest safe suites passed
`456 + 77 + 19 = 552/552` after the later slide-`07` work.

This grants no real/private decode, source-locator use, rendering, Preview,
OCR, package emission, WB action, publication, push, or Release. Six distinct
accepted PNGs, their ignored locator/product data, eight shared-slide neutral
redesigns, content/provenance review, visual QA, and controlled `1 -> 5 -> 15`
runs remain later gates.
