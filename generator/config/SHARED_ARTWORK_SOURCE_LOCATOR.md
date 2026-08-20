# Shared Artwork source locator

Status: `CANDIDATE_PREPARATION_ONLY / NO_WRITE / NO_DECODE / NO_RENDER`
Release: `BLOCKED`

This standalone contract prepares one local Artwork PNG for size-independent
shared-slide content. It is not an accepted integration decision, is not
imported by `project_generator.py`, and does not route the source to any slide.
No real or private locator/source was read while preparing or testing it.

## Local-only selection

The tracked shape-only example is
`examples/shared_artwork_source_locator.example.json`; it contains placeholders
and is not a runtime locator. A populated locator must use the exact ignored
name `shared_artwork_source_locator.local.json` and be selected explicitly or
through only `HOLSTORY_SHARED_ARTWORK_SOURCE_LOCATOR`. There is no implicit
locator default. Locator, product-data, repository, and source-root paths must
be on a fixed local Windows drive. UNC, device, mapped-network, drive-relative,
and lexical alias paths are rejected before the first filesystem operation.

The root `.gitignore` contains the exact rule:

```text
**/shared_artwork_source_locator.local.json
```

## Exact authority and intentionally absent fields

The locator identity is exactly `(artwork_id, format_code)`. The standalone
preflight uses that pair only to select the same already validated product
record and format from the accepted product-data binding. It performs no trim,
case folding, Unicode normalization, fallback, format inference, filename
parsing, or source-aspect inference.

The contract contains no physical size, selected size, seller article, SKU,
WB article, barcode, Group Profile, slide ID, renderer, or Release field. A
shared Artwork source therefore cannot become exact-SKU geometry authority or
silently replace any of the six slide-`06` sources. Format is required because
accepted shared Media Masters are never reused across formats.

## Dedicated source root and one PNG

`source_root` must be an absolute dedicated directory outside the tracked
repository. The runtime pins that tracked repository from its own canonical
module location; a caller cannot redefine the exclusion boundary. The source
root must not be a filesystem root or reparse point and must contain
the exact UTF-8 marker file:

```text
.hmos-controlled-shared-artwork-source-root
```

with the exact bytes:

```text
HMOS CONTROLLED SHARED ARTWORK SOURCE ONLY
```

The singular `record` identifies one contained relative `.png` file with its
expected lowercase SHA-256, IHDR width/height, and fixed role
`SIZE_INDEPENDENT_SHARED_SLIDE_ARTWORK_CONTENT`. The runtime rejects absolute
or traversing paths, unsafe Windows names, missing files, directories,
symlinks/reparse points, unsupported containers, malformed PNG chunks/CRCs,
unexpected critical chunks, a changed digest, or a changed extent. It parses
the PNG container only; it does not decompress or decode image pixels.

## Point-of-use rule

The locator library returns an opaque plan containing one opaque handle; their
representations contain no local path, Artwork identity, format identity, or
source digest. The standalone preflight returns only the redacted aggregate
summary below and discards that plan. Before any future decoder could receive
bytes, `read_verified_shared_artwork_source_bytes()` requires the same exact
Artwork-format authority, revalidates the marker root and contained regular
file, repeats stable file-identity/SHA/IHDR/extent checks, and returns those
exact in-memory bytes. A future decoder must consume that payload and must not
reopen the path.

Passing the boundary always leaves these facts false:

- `source_content_reviewed`
- `source_provenance_approved`
- `visual_qa_passed`
- `decode_execution_allowed`
- `render_execution_allowed`
- `release_execution_allowed`

The SHA and exact identity prove integrity and binding only. They do not prove
usage rights, content suitability, visual quality, geometry neutrality of a
slide, renderer readiness, or Release approval.

## Standalone no-write preflight

`generator/runtime/shared_artwork_source_preflight.py` accepts ignored bound
product JSON through `--product-data` or `HOLSTORY_PRODUCT_DATA`, and the exact
locator through `--source-locator` or its named variable. It emits aggregate
JSON only. It has no write, decode, Hero, OCR, network, WB, package, Preview,
or Release path.

Running this preflight against any real/private file requires the user to
select or approve those exact local inputs first. This candidate itself grants
no such runtime authorization.
