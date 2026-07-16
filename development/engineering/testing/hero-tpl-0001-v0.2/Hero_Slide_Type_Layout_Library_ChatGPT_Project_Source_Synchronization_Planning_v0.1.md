# Hero Slide Type — Layout Library ChatGPT Project Source Synchronization Planning

Document Type: Temporary Engineering Planning Record

Planning Date: `2026-07-16`

Engineering Object: `Synchronization of the ChatGPT Project source set with the completed local HOLSTORY Layout Library v1.2 Knowledge Integration state`

Planning Status: `Completed`

Synchronization Plan: `Prepared — Not Authorized`

ChatGPT Project Sources: `Not Modified`

## 1. Objective

Determine the minimum exact set of local operational files required to synchronize the ChatGPT Project source corpus with the successfully recorded local Knowledge Integration state without uploading temporary engineering evidence, candidates, recovery copies or duplicate Layout Library files.

## 2. Evidence Basis

```text
Local Recording Report
Hero_Slide_Type_Layout_Library_Knowledge_Integration_Recording_Report_v0.1.md

SHA-256
84169706FBA08C483950D47186EEB2BD15053A1A27A053BD5941389B2061AAE3

Local Recording Result
PASS
```

## 3. Required Source Set

Exactly three local operational knowledge components are required.

| Component | Local Source | Version / State | Size | SHA-256 |
|---|---|---|---:|---|
| Knowledge Index | `HOLSTORY_AI_KNOWLEDGE_INDEX.xlsx` | `2.3 — Synchronized` | 41,340 bytes | `AE3EAD815AE8572AEBC279BC2B6058440A5D05F2E6B9EF33B6391BF4D649E58E` |
| Project Start Prompt | `knowledge/HOLSTORY_Project_Start_Prompt.md` | `1.1 — Active` | 665 bytes | `CF9E85B0BE7B1023AC7ECF19F8CF44127ECD605BA207182145F101378A9A6FDD` |
| Layout Library | `knowledge/HOLSTORY_Layout_Library_v1.2.docx` | `1.2 — Approved` | 39,774 bytes | `996153AAC7FADE4EE350285CEE305E83E7D24ABCC5F76B970D8160FDB2BDDDC4` |

The operational Knowledge Pack Layout Library copy has the same Layout Library SHA-256 and must not be uploaded as a second duplicate source.

## 4. Current ChatGPT Project Source Evidence

The latest user-provided project-source inventory identifies:

- `HOLSTORY_AI_KNOWLEDGE_INDEX(9).xlsx`, dated 2026-07-13;
- `HOLSTORY_Layout_Library_v1.1.docx`, dated 2026-07-13;
- no visible `HOLSTORY_Project_Start_Prompt.md` entry in that inventory.

Therefore:

- the visible Index source predates the local 2.3 Recording and requires replacement;
- the visible Layout Library v1.1 source requires replacement with Approved v1.2;
- the current presence and identity of the Project Start Prompt source cannot be confirmed from the supplied inventory and must be checked during execution.

## 5. Planned Source Actions

| ChatGPT Project Source | Planned Action |
|---|---|
| existing `HOLSTORY_AI_KNOWLEDGE_INDEX(9).xlsx` or other prior Index source | replace with local operational `HOLSTORY_AI_KNOWLEDGE_INDEX.xlsx` 2.3 |
| existing `HOLSTORY_Layout_Library_v1.1.docx` | replace with local canonical `HOLSTORY_Layout_Library_v1.2.docx` |
| existing prior `HOLSTORY_Project_Start_Prompt.md`, if present | replace with local active 1.1 file |
| Project Start Prompt source, if absent | add local active 1.1 file |

## 6. Minimum Execution Sequence

1. open the ChatGPT Project source list;
2. confirm the currently visible old Index, Layout Library and Project Start Prompt entries;
3. upload the three exact local files identified in Section 3;
4. verify that all three new files appear successfully;
5. remove superseded Index, Layout Library v1.1 and prior Prompt entries only after the new files are visible;
6. retain exactly one current source for each of the three components;
7. verify names, visible upload state and absence of obsolete duplicates;
8. create a separate synchronization confirmation record only after user confirmation of the final visible source list.

Uploading new sources before removing superseded ones preserves a recoverable source set if an upload fails.

## 7. Required Final Visible State

```text
HOLSTORY_AI_KNOWLEDGE_INDEX.xlsx
Current local content: 2.3 — Synchronized

HOLSTORY_Project_Start_Prompt.md
Current local content: 1.1 — Active

HOLSTORY_Layout_Library_v1.2.docx
Current local content: 1.2 — Approved
```

No superseded v1.1 Layout Library, prior Index or prior Project Start Prompt source remains in the ChatGPT Project after successful verification.

## 8. Files Not Included

- recording-ready candidates and candidate overlays;
- recovery copies;
- Recording Authorization and Recording report;
- QA reports and rendered verification images;
- the operational Knowledge Pack duplicate of Layout Library v1.2;
- Production Rules files, because they were not changed by this integration;
- Product Registry, Product Passport, SKU or other unrelated project files.

## 9. Verification Boundary

The ChatGPT Project interface does not expose repository SHA-256 verification. Source identity must therefore be controlled by selecting the exact local paths and confirming the final visible filenames and upload state. Local hashes in Section 3 remain the authoritative pre-upload identities.

## 10. Not Authorized by This Planning Result

- uploading or deleting any ChatGPT Project source;
- changing any local file;
- changing architecture, Production Rules, libraries or downstream objects;
- creating additional knowledge documents;
- commit or push.

## 11. Planning Result

```text
ChatGPT Project Source Synchronization Planning
Completed

Required Source Set
Three Files — Defined

ChatGPT Project Sources
Unchanged
```

## 12. Next Lifecycle Gate

```text
ChatGPT Project Source Synchronization Authorization
Ready — Not Conducted
```

Planning does not upload, replace or delete project sources automatically.
