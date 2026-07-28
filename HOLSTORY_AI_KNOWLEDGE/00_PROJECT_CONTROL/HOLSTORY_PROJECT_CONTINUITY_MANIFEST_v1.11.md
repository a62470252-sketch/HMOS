# HOLSTORY Project Continuity Manifest v1.11

Status: Active project loading manifest

Date: 2026-07-27

Scope: ChatGPT project knowledge for continued HOLSTORY card production.

## Purpose

This manifest defines current loading order, authority boundaries and conflict resolution. It creates no new Production Rule, Layout, SEO rule, QA rule or Product Data.

HOLSTORY Production Rules v1.7 remains the single authoritative source for new HOLSTORY production rules.

## Required default loading order

### 1. Production Rules

Load:

`01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.7.md`

Use only records whose internal status is `Approved`.

### 2. Layout Library

Load:

`02_LAYOUT_LIBRARY/Approved/HOLSTORY_Layout_Library_v1.13.docx`

For Main Category `Цветы` with Portrait orientation, additionally load:

`02_LAYOUT_LIBRARY/Approved/HOLSTORY_Category_Layout_Flowers_v1.0.docx`

This document is the exact Approved authority for `CAT-LAY-FLOWERS-001` Portrait and `TECH-FLOWERS-P-001`.

Do not treat it as approval of `TECH-FLOWERS-H-001` or another Main Category.

### 3. Glass Utility Visual Specification

Load for Materials, Size, Package and Support:

`02_LAYOUT_LIBRARY/Approved/HOLSTORY_Glass_Utility_Visual_Specification_v1.0.md`

### 4. Collection Profile

Load one Approved profile selected for the artistic slides of the current painting variant.

For White Flowers load:

`03_LIB/Approved/HOLSTORY_Collection_Profile_White_Flowers_v1.1.md`

For other approved Collections load their current Approved profile listed in Knowledge Index v1.7.

Different variants inside one combined marketplace card may use different Collections. Technical slides use the Category Technical Set selected by category and orientation, not the variant Collection.

### 5. Prompt Library and Prompt Objects

Load:

`03_PROMPT_LIBRARY/Approved/HOLSTORY_Prompt_Library_Standard_v1.3.md`

When generating Portrait Hero for White Flowers, additionally load:

`03_PROMPT_LIBRARY/Approved/HOLSTORY_Prompt_WF-Q01_Hero_v2.0.md`

The Prompt Object is an executable specification. It does not override Production Rules, Category Layout, Product Data or Collection Profile.

### 6. Start Context cumulative modules

Load in this order:

1. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_0.docx`
2. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_2_Final.docx`
3. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_3_Final.docx`
4. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_4_Final.docx`
5. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v5_0_Final.docx`
6. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v5_1_Final.docx`

These modules remain unchanged, are cumulative operational memory and do not override current Approved rules.

### 7. Approved operational standards and QA

Load when the corresponding work is performed:

- SEO: `05_HOLSTORY_SEO/Approved/HOLSTORY_SEO_Standard_v1.2.md`
- Card QA: `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.3.md`
- Size QA: `06_HOLSTORY_QA/Approved/HOLSTORY_Size_Layout_QA_Checklist_v1.2.md`

### 8. Product Data on demand

Load when verified product facts, identifiers, Passport data, SKU data or Variant Codes are required:

- `08_PRODUCT_DATA/Approved/HMOS-AI-054.pdf`
- `08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx`
- `08_PRODUCT_DATA/Approved/HOLSTORY_Product_Master_Registry_Registration_Definition_v1.1.md`

## Excluded history and Testing

All earlier Approved versions remain preserved for traceability and are excluded from default loading when a newer version is active.

This includes Manifest v1.10, Knowledge Index v1.6, Prompt Library Standard v1.2 and White Flowers Profile v1.0.

Testing, Working, Draft and Proposal files are excluded from normal production unless this manifest explicitly activates them.

## Conflict priority

1. Approved HOLSTORY Production Rules.
2. Approved HOLSTORY Layout Library and exact Category Layout specifications.
3. Approved Product Data and operational Product Registry.
4. Selected Approved Collection Profile and Glass Utility Visual Specification.
5. Approved Prompt Library Standard and applicable Approved Prompt Object.
6. Approved operational standards and QA checklists.
7. Required Start Context modules.
8. Supporting HMOS references.
9. Historical, Testing, Working, Draft and Proposal material.

An image reference controls spatial structure only within its approved scope. Newer Approved text rules override obsolete wording, badges or prohibited elements visible in historical references.

## Recommended instruction to a new chat

> Load sources in Manifest v1.11 order. Treat Production Rules v1.7 as the single source of new production rules. Use Layout Library v1.13 and the exact Category Layout «Цветы» v1.0 for Portrait Flowers. For White Flowers load Collection Profile v1.1. Use Prompt Library Standard v1.3. When generating White Flowers Portrait Hero, use the complete Approved Prompt Object WF-Q01 Hero v2.0, preserve the supplied Artwork absolutely and generate only its surrounding composition. Apply current Product Data and QA. Do not restore obsolete size badges or oversized badges visible in historical references.

## Change in v1.11

- Activated Prompt Library Standard v1.3.
- Activated Approved Prompt Object `WF-Q01 Hero v2.0`.
- Activated White Flowers Collection Profile v1.1.
- Preserved Production Rules v1.7, Layout Library v1.13, Category Layout «Цветы» v1.0 and all other active standards unchanged.
- Preserved replaced Approved versions as excluded history.

