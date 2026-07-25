# HOLSTORY Project Continuity Manifest v1.2

Status: Active project loading manifest  
Date: 2026-07-15  
Scope: ChatGPT project knowledge for continued HOLSTORY card production.

## Purpose

This manifest defines document loading, authority boundaries and controlled use of Testing material. It creates no Production Rule, Layout, SEO rule, QA rule or prompt standard.

## Required default loading order

### 1. Production Rules

Load:

`01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.3.md`

Use only records whose internal status is `Approved`. Internal Testing records remain non-binding.

### 2. Layout Library

Load:

`02_LAYOUT_LIBRARY/Approved/HOLSTORY_Layout_Library_v1.1.docx`

Version 1.0 is retained for traceability. The unresolved reference to `HOLSTORY Size Layout QA Checklist v0.1 (Approved)` remains an architecture warning and must not be silently replaced.

### 3. Start Context cumulative modules

Load in this exact order:

1. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_0.docx`
2. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_2_Final.docx`
3. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_3_Final.docx`
4. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_4_Final.docx`
5. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v5_0_Final.docx`
6. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v5_1_Final.docx`

These modules are operational memory. Later versions add thematic content and do not fully replace earlier modules.

### 4. Product Data on demand

Load when product facts, identifiers, Passport data or SKU data are required:

- `08_PRODUCT_DATA/Approved/HMOS-AI-054.pdf`
- `08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.0.xlsx`
- `08_PRODUCT_DATA/Approved/HOLSTORY_Product_Master_Registry_Registration_Definition_v1.0.md`

## Controlled Testing working documents

The following documents consolidate rules that already exist in Start Context and Production Rules:

- `03_PROMPT_LIBRARY/Testing/HOLSTORY_Prompt_Library_Working_v0.1.md`
- `05_HOLSTORY_SEO/Testing/HOLSTORY_SEO_Working_Standard_v0.1.md`
- `06_HOLSTORY_QA/Testing/HOLSTORY_Card_QA_Checklist_v0.2.md`
- `06_HOLSTORY_QA/Testing/HOLSTORY_Size_Layout_QA_Checklist_v0.1.md`

They may be used when the user explicitly authorizes work with Testing documents. They remain non-binding, must not override Approved sources and must not be promoted automatically.

The Size Layout QA Checklist is undergoing validation in another branch. Its controlling project status is `Testing — external validation in progress`. Internal `Approved` statements in the file are provisional and have no architectural force until the user records a separate approval decision.

Recommended instruction to a new chat:

> Use the listed Testing documents as working guidance. If they conflict with Approved material, follow Approved material and report the conflict. Do not promote Testing content or create a new standard without approval.

## Existing HMOS references

Folders `02_TPL`, `03_LIB`, `06_CONTENT`, `07_SEO` and `14_AI` are supporting HMOS references. They do not override HOLSTORY sources.

Important correction:

- `HMOS-SEO-001` regulates HMOS object naming.
- `HMOS-SEO-002` regulates corporate KPI.

Neither is a marketplace SEO standard for HOLSTORY cards.

## Testing proposals not used by default

Files under `90_TESTING/Not_Default_Load` remain excluded from normal work:

- `HOLSTORY_Layout_Library_v2_Proposal.xlsx`
- `HMOS_Product_Master_Registry_Draft_v1.1.xlsx`

## Conflict priority

1. Approved HOLSTORY Production Rules.
2. Approved HOLSTORY Layout Library.
3. Approved Product Data and operational Product Registry.
4. Required Start Context modules.
5. Explicitly authorized Testing working documents.
6. Supporting HMOS references.
7. Testing proposals and new AI ideas.

Testing material never overrides Approved material.

## Change in v1.2

- Added the discovered Size Layout QA Checklist v0.1 without editing its content.
- Classified it as Testing while external validation is in progress.
- Replaced the missing-file warning with an unresolved-approval warning.
- Activated Card QA Checklist v0.2; v0.1 remains preserved for traceability.
