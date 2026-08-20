# Decision: Record the all-15 source provenance observation

Date: 2026-08-21

Status: `ACCEPTED`

## Scope and authority

The user selected the local source bank and authorized local work with those
files. The standard-library provenance preflight may therefore locate the exact
15 byte-pinned source hashes in that bank and inspect only their container
structure and embedded provenance markers. It must not decode pixels, modify a
source, reveal local paths, render, publish, upload to WB, create a Release, or
push Git history.

This record accepts the technical observation, not a provenance certificate.
It does not change the separate Artwork `1042` usage-rights decision and does
not infer an all-15 usage-rights conclusion.

## Observed result

`generator/runtime/source_provenance_preflight.py` matched every one of the 15
tracked source SHA-256 values to at least one local source-bank file. Duplicate
local copies with identical bytes were counted but did not create additional
Artwork identities. All 15 containers passed the bounded JPEG/PNG structural
inspection used by this preflight.

No selected source contains an embedded PNG `caBX`/`c2pa` container or JPEG
APP11 JUMBF/C2PA payload. Consequently, no OpenAI, `c2pa.created`, or
`trainedAlgorithmicMedia` marker was available to inspect, and no signature
validation was possible. Technical provenance was observed, but
`source_provenance_approved` remains false.

Artwork `2008` is a valid PNG container stored under a `.jpg` filename. The
source hash is exact and the clean shared master is a correctly named PNG, so
this is recorded as a source-bank filename diagnostic rather than silently
rewriting or renaming the original.

The path-free result is
`pipeline/all_15_source_provenance_observation_v1.json`. It records source-level
visual review separately from provenance: all 15 exact sources were previously
reviewed as flat Artwork images, while composed-card, mobile, and Release visual
QA remain false.

## Non-authority

This observation grants no decode or render permission and does not revive the
consumed Artwork `1042` Preview. Any new Preview, batch execution, WB action,
publication, Release, or push still requires its applicable separate authority.
