# HOLSTORY Project Continuity Manifest v1.10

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

Use its Approved functional Layouts, nine Category Layout masters and controlled registry of 18 Category Technical Sets. A registry entry is not a finished visual template until its exact structure is separately Approved.

For Main Category `Цветы` with Portrait orientation, additionally load:

`02_LAYOUT_LIBRARY/Approved/HOLSTORY_Category_Layout_Flowers_v1.0.docx`

This document is the exact Approved authority for `CAT-LAY-FLOWERS-001` Portrait and `TECH-FLOWERS-P-001`.

Do not treat it as approval of `TECH-FLOWERS-H-001` or another Main Category.

### 3. Glass Utility Visual Specification

Load for Materials, Size, Package and Support:

`02_LAYOUT_LIBRARY/Approved/HOLSTORY_Glass_Utility_Visual_Specification_v1.0.md`

### 4. Collection Profile

Load one Approved profile selected for the artistic slides of the current painting variant:

- `03_LIB/Approved/HOLSTORY_Collection_Profile_White_Flowers_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Soft_Pastel_Blossoms_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Blue_Violets_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Blue_Meadow_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Red_Romance_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Scarlet_Poppies_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Summer_Meadow_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Winter_Botanicals_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Country_Botanical_v1.0.md`
- `03_LIB/Approved/HOLSTORY_Collection_Profile_Jewel_Flowers_v1.0.md`

Different variants inside one combined marketplace card may use different Collections. Technical slides use the Category Technical Set selected by category and orientation, not the variant Collection.

### 5. Start Context cumulative modules

Load in this order:

1. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_0.docx`
2. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_2_Final.docx`
3. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_3_Final.docx`
4. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_4_Final.docx`
5. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v5_0_Final.docx`
6. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v5_1_Final.docx`

These modules remain unchanged, are cumulative operational memory and do not override current Approved rules.

### 6. Approved operational standards and QA

Load when the corresponding work is performed:

- Prompt: `03_PROMPT_LIBRARY/Approved/HOLSTORY_Prompt_Library_Standard_v1.2.md`
- SEO: `05_HOLSTORY_SEO/Approved/HOLSTORY_SEO_Standard_v1.2.md`
- Card QA: `06_HOLSTORY_QA/Approved/HOLSTORY_Card_QA_Checklist_v1.3.md`
- Size QA: `06_HOLSTORY_QA/Approved/HOLSTORY_Size_Layout_QA_Checklist_v1.2.md`

### 7. Product Data on demand

Load when verified product facts, identifiers, Passport data, SKU data or Variant Codes are required:

- `08_PRODUCT_DATA/Approved/HMOS-AI-054.pdf`
- `08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.1.xlsx`
- `08_PRODUCT_DATA/Approved/HOLSTORY_Product_Master_Registry_Registration_Definition_v1.1.md`

## Excluded history and Testing

All earlier Approved versions remain preserved for traceability and are excluded from default loading when a newer version is active. Manifest v1.9 and Knowledge Index v1.5 remain historical.

Testing, Working, Draft and Proposal files are excluded from normal production unless this manifest explicitly activates them.

## Conflict priority

1. Approved HOLSTORY Production Rules.
2. Approved HOLSTORY Layout Library and its explicitly activated exact Category Layout specifications.
3. Approved Product Data and operational Product Registry.
4. Selected Approved Collection Profile and Approved Glass Utility Visual Specification.
5. Approved operational standards and QA checklists.
6. Required Start Context modules.
7. Supporting HMOS references.
8. Historical, Testing, Working, Draft and Proposal material.

Production Rules remain the highest authority for production decisions.

## Recommended instruction to a new chat

> Load sources in Manifest v1.10 order. Treat Production Rules v1.7 as the single source of new production rules. Use Layout Library v1.13 for functional Layouts, the nine-category architecture and 18 Category Technical Sets. When Main Category is `Цветы` and orientation is Portrait, load HOLSTORY Category Layout «Цветы» v1.0 as the exact specification for CAT-LAY-FLOWERS-001 and TECH-FLOWERS-P-001. Do not infer approval for the Horizontal Flowers Layout or another category. Select one of the ten Approved Collection Profiles for the Artistic and Emotional slides of each painting variant; different variants in one combined marketplace card may use different Collections. Technical slides use the selected Category Technical Set and do not inherit the individual Collection. Apply Glass Utility Visual Specification v1.0 to technical slides. Use Product Master Registry v1.1 and Registration Definition v1.1 for verified product data and identifiers. Preserve cumulative Start Context modules as operational history. Use Prompt v1.2, SEO v1.2, Card QA v1.3 and Size QA v1.2 within their stated scope. Do not use superseded, historical, Testing, Working, Draft or Proposal material as current guidance.

## Change in v1.10

- Activated Production Rules v1.7 and Layout Library v1.13.
- Activated the exact Portrait specification HOLSTORY Category Layout «Цветы» v1.0.
- Activated Card QA v1.3 and Size QA v1.2.
- Activated Knowledge Index v1.6.
- Preserved Manifest v1.9, Knowledge Index v1.5 and all replaced Approved document versions as excluded history.
