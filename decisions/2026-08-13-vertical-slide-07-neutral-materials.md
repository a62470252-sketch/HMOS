# Decision: vertical slide 07 neutral materials asset

Date: 2026-08-13
Status: `ACCEPTED` under delegated stabilization autonomy
Implementation state: `INTEGRATED_LOCAL_NO_PUSH`
Execution state: `NO_RENDER_GEOMETRY_AND_CONTENT_GUARD_ONLY`
Release effect: none; Release remains `BLOCKED`

## Decision

Vertical shared slide `07` replaces the historical product-form reference with
a new flat materials infographic. The exact local PNG is
`layered_templates/07_Materials_GEOMETRY_NEUTRAL_AI_R2.png`, `1844451` bytes,
SHA-256
`1f736a9c16547494336dc1505fee1a092daa57987adafffd2c15f97e9994f1ad`.
Its exact vertical effective-configuration certificate is
`3020a53053fa7234763844a0cf0f2b30d2b996dba6019ab5ee531617db893d51`.

The image contains only flat circular macro material swatches and the neutral
title `Материалы`; it depicts no finished product, frame corner, side return,
backing, perspective plane, dimensions, or size-bearing aspect ratio. This
closes the old slide `07` geometry conflict for these exact bytes/config only.

## Claim and provenance boundary

The asset was generated and iteratively edited with OpenAI ImageGen in the
current controlled task. Its embedded PNG `caBX` C2PA manifest identifies
OpenAI Media Service and trained algorithmic media and is intentionally
retained; its cryptographic signature was not independently validated in this
task. The visible statements are:

- `Холст с цифровой печатью`;
- `Холст на подрамнике`;
- `Галерейная натяжка`.

The existing `verified_fact_guard` is narrowed so the bitmap is shown only
when a separately derived registry-claim verdict and all four supporting facts
are exact `true`: `material_claims_authorized`, `materials_verified`,
`canvas_feature_verified`,
`stretch_feature_verified`, and `print_feature_verified`. Otherwise the
existing unverified placeholder is rendered. Release readiness requires the
same facts plus the material value.

## Limits

The neutral pin certifies only independence from physical SKU geometry for the
exact vertical bytes/configuration. It does not approve the truth of absent
registry facts, source pixels, rendering, visual QA of a rendered card, real
data access, WB activity, publication, push, or Release. Any byte, text,
configuration, renderer, format, or guard change requires a separate review
and pin.
