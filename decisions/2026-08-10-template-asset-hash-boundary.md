# Decision: template-asset hash boundary for neutral slide certification

Date: 2026-08-10<br>
Status: `ACCEPTED` under delegated stabilization authority<br>
Release effect: none; Release remains `BLOCKED`

## Context

The accepted ten shared cards may be reused across sizes only after each exact
effective slide is proven geometry-neutral. A configuration-only digest is not
enough when the visible result depends on template or lighting image bytes that
can change without changing the JSON.

## Decision

1. A future geometry-neutral certificate is bound to the complete effective
   slide after format-variant merge and to the lowercase SHA-256 of the exact
   resolved template bytes.
2. When an effective slide uses a lighting template, its exact resolved bytes
   and SHA-256 are part of the same certificate boundary.
3. The generator, not a local config or caller, resolves these assets. Paths
   must be relative, contained inside the approved-reference root or active
   generator source root according to the reviewed scope, and must name regular
   files. A caller-supplied resolved-hash field is overwritten by the hash of
   the file actually found.
4. Asset resolution and hashing occur before slide-policy approval and before
   the first output directory. Errors are fixed and value-free.
5. The reviewed neutral-certificate map remains empty. This decision creates a
   trustworthy boundary for later certification; it does not certify a slide.

## Current visual review

The current vertical candidates were rechecked without rendering:

- slide `05`, `05_Details_SEMANTIC_CLEAN.png`, SHA-256
  `e178f4cb8dcea793dcb9c75f499a84c0fb73e95fa6e94209db0e5aaeed6ed0e7`:
  editorial artwork crops and a plausible geometry-neutral candidate, but not
  certified because its replacement/content behavior still needs review;
- slide `07`, `07_Materials.png`, SHA-256
  `80f2c356a9b89e7c1ac5068ec15164a004eb30c9ac9304cca0ef68d2eb66f1a7`:
  depicts canvas, stretcher and a wrapped product corner, so it is not accepted
  as geometry-neutral;
- slide `08`, `08_Completeness.png`, SHA-256
  `4273773687b81d8308f83a8bc5d09060189aaaf37fdb1607ef7d1153d55b2546`:
  depicts the product back, stretcher, mounting parts and packaging, so it is
  not accepted as geometry-neutral;
- slide `11`, `11_Support.png`, SHA-256
  `c4a03442269379ddf934b114a75443a20b618ca0128a65112e79806cab9b2bec`:
  icon/support composition and a plausible geometry-neutral candidate, but not
  certified without an independent effective-config and asset review.

## Boundaries

This decision does not approve the current templates, fonts, text, product
claims, corner optics, Hero projection, rendering, Preview, Release, package
emission, WB upload, network access, push, or publication. Before renderer
unlock, the asset hash must also be rechecked at point of use, or rendering must
consume the already verified bytes, so a file change between preflight and load
cannot bypass the certificate.
