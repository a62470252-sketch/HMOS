# Decision: no-write six-size source-locator preflight

Date: 2026-08-10<br>
Status: `ACCEPTED` under `2026-08-09-delegated-stabilization-autonomy.md`<br>
Release effect: none; Release remains `BLOCKED`

## Decision

The reviewed Phase 11 local locator may be connected only through a separate
standard-library no-write preflight. It must not be imported by the render
generator or used as an execution unlock.

The accepted preflight contract is:

1. The root ignore policy contains the exact rule
   `**/source_geometry_locator.local.json`. The tracked example and near-name
   backup files are not runtime locators and are not covered by that exact rule.
2. Bound product data is selected only by the documented explicit path or
   `HOLSTORY_PRODUCT_DATA`. The source locator is selected only by an explicit
   path or `HOLSTORY_SOURCE_GEOMETRY_LOCATOR`; it retains the exact mandatory
   filename and has no implicit default.
3. The locator's exact Artwork identity selects one already validated product
   record in memory. No CLI Artwork value, trim, case fold, Unicode
   normalization, seller-article parsing, fallback, or default product may
   select the record.
4. Product JSON is copied into a strict plain-JSON boundary before authority
   validation. Comparable objects, non-finite values, malformed or duplicate
   JSON, missing exact records, and any incomplete six-size binding fail closed
   with fixed value-free codes.
5. The Phase 11 boundary then verifies the dedicated external root, exact six
   physical sizes, contained distinct regular PNGs, complete hashes, PNG
   structure and dimensions, and the path-free exact geometry/raster plan.
6. The CLI imports no Hero, OpenCV, Pillow, NumPy, renderer, browser, OCR,
   network, WB, or package code. It performs no mkdir/write/copy/render action
   and emits only aggregate JSON without paths, Artwork identity, seller/WB
   identity, source hashes, or source bytes.
7. A passing result keeps content review, provenance approval, visual QA,
   renderer execution, and Release false. The render generator remains
   disconnected from the returned plan.

## Real-data boundary

No populated locator, real product catalog, or real source image is created or
validated by this decision. A future task may run the preflight against local
files only after the user selects or approves those files for validation. Even
then, a PASS proves integrity and geometry compatibility, not that the pixels
belong to the accepted Artwork or may be rendered.

## Supersession

This decision supersedes only two Phase 11 integration blockers in the isolated
candidate: absence of the exact ignore rule and absence of a safe operational
no-write entry point. It does not connect the locator to `project_generator`,
approve source content, change `10+1`, unlock Hero/render/Release, or supersede
any product-data, geometry, visual, security, or publication authority.
