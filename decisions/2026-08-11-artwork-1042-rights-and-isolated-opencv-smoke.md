# Decision: Artwork 1042 usage rights and isolated OpenCV smoke

Date: 2026-08-11<br>
Status: `USER_CONFIRMED`<br>
Release effect: none; Release remains `BLOCKED`

## Direct user confirmation

The user confirms that they have the right to use Artwork `1042` in HOLSTORY
marketplace cards.

For this exact Artwork only, the current usage-rights state is
`SOURCE_USAGE_RIGHTS_USER_CONFIRMED`. This supersedes the earlier
`SOURCE_PROVENANCE_UNAPPROVED` and rights-pending status recorded by the
one-exact-SKU pilot decision. It is a direct user attestation, not an external
license audit, and it does not approve source content, claims, composition, or
visual quality.

This confirmation does not apply to another Artwork, template, font, profile
asset, or third-party material.

## Authorized OpenCV operation

The user authorizes one controlled dependency operation with this exact scope:

- install `opencv-python-headless==4.14.0.94` from the official PyPI package
  index into a dedicated isolated local environment outside the repository;
- do not install it into the system or user-global Python environment;
- do not change persistent environment variables, interpreter registration,
  shell profiles, repository configuration, or tracked dependency files;
- after installation, run only an import/API check and a synthetic in-memory
  no-render smoke test;
- the smoke test must not read the real Artwork, product data, private locator,
  credentials, WB data, or repository assets, and must not create a rendered
  image, package, report, or other project output;
- durable reporting may record only the exact requested package version and
  aggregate success/failure facts, without local paths or private values.

## Completed controlled result

The authorized operation completed with state
`PASS_ISOLATED_CV2_SMOKE_NO_RENDER`:

- the exact official Windows x64 wheel for
  `opencv-python-headless==4.14.0.94` matched the size and SHA-256 published by
  the official PyPI service before installation;
- installation was limited to a versioned isolated local target outside the
  repository and outside OneDrive;
- the base Python remained without `cv2`, and its existing NumPy `2.3.5`
  installation was unchanged;
- the isolated import reported OpenCV `4.14.0`;
- four synthetic in-memory API checks passed: `cvtColor`, `resize`,
  `warpPerspective`, and `GaussianBlur`;
- no GUI API was used, and the synthetic smoke performed no project/source
  file I/O, source mutation, real-image decode, render, or OCR;
- no persistent environment variable, interpreter registration, shell profile,
  repository configuration, or tracked dependency file was changed;
- no network action occurred after the authorized package download.

No private install path, wheel filename, wheel digest, source path, source
digest, or product/WB identity is recorded in durable project memory.

## Explicit limits

This decision grants no real-image decode or render, Hero execution, OCR,
content approval, visual QA approval, profile apply, package emission, WB
activity, publication, Git push, network destination other than the official
PyPI service endpoints needed for the authorized install, or Release
permission.

The successful installation and smoke establish isolated dependency
availability only. They do not unlock the decoder, renderer, package path, WB
path, publication, push, or Release gates.

## Supersession

This decision supersedes only:

1. the `SOURCE_PROVENANCE_UNAPPROVED` / rights-pending state for Artwork `1042`
   within the one-exact-SKU pilot; and
2. the prior statement that no OpenCV installation had been authorized.

It does not supersede the exact-SKU selection, source-integrity checks,
six-size contract, five blocked sizes, content-review and visual-QA gates,
product-data authority, one-centimetre geometry authorities, secret-safety
policy, renderer locks, WB locks, publication block, push block, or Release
block.
