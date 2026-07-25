# HOLSTORY Project Continuity Manifest v1.0

Status: Active project loading manifest  
Date: 2026-07-14  
Scope: ChatGPT project knowledge for continued HOLSTORY card production.

## Purpose

This manifest defines how the project must load the available documents so that accumulated card quality, approved production decisions and product facts are not lost.

It does not create a new Production Rule, Layout, Prompt, SEO standard or QA standard. It only defines the loading order and the authority boundary of existing documents.

## Required loading order

### 1. Production Rules — highest authority

Load first:

`01_PRODUCTION_RULES/Approved/HOLSTORY_Production_Rules_v1.3.md`

Use only rules whose internal status is `Approved`. Records with status `Testing`, including PR-00-003, remain non-binding.

### 2. Layout Library

Load next:

`02_LAYOUT_LIBRARY/Approved/HOLSTORY_Layout_Library_v1.1.docx`

Version 1.0 is retained for traceability and is not the preferred working version.

Known dependency gap: Layout v1.1 references `HOLSTORY Size Layout QA Checklist v0.1 (Approved)`, but the referenced file is not present in the available repository. Do not invent or silently replace this checklist.

### 3. Start Context — cumulative working modules

Load these files in this exact order:

1. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_0.docx`
2. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_2_Final.docx`
3. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_3_Final.docx`
4. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v4_4_Final.docx`
5. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v5_0_Final.docx`
6. `04_START_CONTEXT/Required_Modules/HOLSTORY_Start_Context_v5_1_Final.docx`

Reason: versions v4.2-v5.1 add separate thematic blocks and are not cumulative replacements. Loading only v5.1 would lose the established workflow, card architecture, SEO rules, Layout selection logic, prompt lifecycle and QA checks.

The files in `04_START_CONTEXT/Archive` are retained for history and are not loaded by default.

### 4. Product Data — on demand

Load when product facts, identifiers, Passport data or SKU data are required:

- `08_PRODUCT_DATA/Approved/HMOS-AI-054.pdf`
- `08_PRODUCT_DATA/Approved/HMOS_Product_Master_Registry_v1.0.xlsx`
- `08_PRODUCT_DATA/Approved/HOLSTORY_Product_Master_Registry_Registration_Definition_v1.0.md`

Product Registry v1.0 remains the operational registry. Files in `90_TESTING` are not operational sources.

### 5. Existing HMOS Knowledge Pack — conditional reference

The existing folders `02_TPL`, `03_LIB`, `06_CONTENT`, `07_SEO` and `14_AI` are preserved without deletion.

They are supporting HMOS references and must not override HOLSTORY Production Rules, Layout Library or Start Context.

Important correction:

- `HMOS-SEO-001` regulates naming of HMOS objects, not Wildberries SEO.
- `HMOS-SEO-002` regulates corporate KPI, not Wildberries SEO.

Do not use these two files as the source of HOLSTORY marketplace SEO rules. Until a separate approved HOLSTORY SEO document exists, use the SEO working rules contained in the required Start Context modules.

## Testing boundary

Files under `90_TESTING/Not_Default_Load` must never be loaded as Approved project knowledge:

- `HOLSTORY_Layout_Library_v2_Proposal.xlsx`
- `HMOS_Product_Master_Registry_Draft_v1.1.xlsx`

They may be used only when the user explicitly requests architecture review, testing or approval work.

## Conflict resolution

When documents conflict, use this priority:

1. Approved HOLSTORY Production Rules.
2. Approved HOLSTORY Layout Library.
3. Approved product information and operational Product Registry.
4. Required Start Context modules in the listed order.
5. Supporting HMOS references.
6. Testing documents and new AI proposals.

Testing material never overrides Approved material.

