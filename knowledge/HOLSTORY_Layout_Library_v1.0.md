# HOLSTORY Layout Library

Version: 1.0

Status: Approved
Type: HOLSTORY Knowledge Document

Canonical Scope: Layout Library

This document is not an HMOS standard.

This document defines the Layout Object Model and contains approved HOLSTORY Layout definitions.

This document defines the object model required to describe existing HOLSTORY card Layouts.

## 0. Layout Object Model

### Layout ID

- Purpose: Unique identifier of a Layout inside the HOLSTORY Layout Library.
- Required: Yes.
- Fill rule: Use one stable ID per Layout. The ID must not be reused for another Layout.

### Name

- Purpose: Human-readable Layout name used by ChatGPT, Codex and operators.
- Required: Yes.
- Fill rule: Use a short, stable name that matches the approved Layout terminology.

### Purpose

- Purpose: Defines why the Layout exists and what buyer or card-generation problem it solves.
- Required: Yes.
- Fill rule: Write one concise sentence. Do not include implementation details or prompt text.

### Category

- Purpose: Defines the functional group of the Layout.
- Required: Yes.
- Fill rule: Use only an approved functional category. New Category values are prohibited without approval from the project architect.

### Slide Type

- Purpose: Defines the specific approved slide type where the Layout may be used.
- Required: Yes.
- Fill rule: Use only an approved Slide Type. New Slide Type values are prohibited without approval from the project architect.

### Composition

- Purpose: Describes the spatial arrangement of the main objects on the slide.
- Required: Yes.
- Fill rule: Describe placement, grouping and balance rules only. Do not include prompt wording.

### Visual Hierarchy

- Purpose: Defines what must be seen first, second and third by the buyer.
- Required: Yes.
- Fill rule: Identify the primary object, secondary objects and accents in priority order. Percentages, when used, describe visual perception priority rather than occupied image area.

### Required Objects

- Purpose: Lists objects that must be present for the Layout to be valid.
- Required: Yes.
- Fill rule: Include only objects without which the Layout fails its purpose.

### Optional Objects

- Purpose: Lists objects that may be used when they improve clarity or conversion.
- Required: Yes.
- Fill rule: Include optional objects only if they do not weaken the Layout purpose or visual hierarchy. If the field is not applicable or no value exists, explicitly specify 'None' or 'Not applicable'. Empty fields are not allowed.

### Forbidden Objects

- Purpose: Lists objects that must not appear in the Layout.
- Required: Yes.
- Fill rule: Include all objects prohibited by Production Rules, QA requirements or Layout-specific constraints.

### Compatible Modules

- Purpose: Defines which production modules may be connected to the Layout.
- Required: Yes.
- Fill rule: Layout references only approved Module IDs. Layout must not duplicate parameters belonging to Camera, Lighting, Interior, Color, Typography or Prompt Components.

#### Camera

- Purpose: Defines compatible camera rules or camera modules.
- Required: Yes.
- Fill rule: Specify approved Camera IDs or state that no camera module applies. If the field is not applicable or no value exists, explicitly specify 'None' or 'Not applicable'. Empty fields are not allowed.

#### Lighting

- Purpose: Defines compatible lighting rules or lighting modules.
- Required: Yes.
- Fill rule: Specify approved Lighting IDs or state that no lighting module applies. If the field is not applicable or no value exists, explicitly specify 'None' or 'Not applicable'. Empty fields are not allowed.

#### Interior

- Purpose: Defines compatible interior rules or interior modules.
- Required: Yes.
- Fill rule: Specify approved Interior IDs or state that no interior module applies. If the field is not applicable or no value exists, explicitly specify 'None' or 'Not applicable'. Empty fields are not allowed.

#### Color

- Purpose: Defines compatible color rules or color modules.
- Required: Yes.
- Fill rule: Specify approved Color IDs or state that no color module applies. If the field is not applicable or no value exists, explicitly specify 'None' or 'Not applicable'. Empty fields are not allowed.

#### Typography

- Purpose: Defines compatible typography rules or typography modules.
- Required: Yes.
- Fill rule: Specify approved Typography IDs or state that no typography module applies. If the field is not applicable or no value exists, explicitly specify 'None' or 'Not applicable'. Empty fields are not allowed.

#### Prompt Components

- Purpose: Defines compatible prompt components used when generating the Layout.
- Required: Yes.
- Fill rule: Specify approved Prompt Component IDs or state that no prompt component applies. If the field is not applicable or no value exists, explicitly specify 'None' or 'Not applicable'. Empty fields are not allowed.

### Production Rules

- Purpose: Links the Layout to applicable HOLSTORY Production Rules.
- Required: Yes.
- Fill rule: Reference Production Rule IDs only. Do not duplicate full rule text unless explicitly approved. If the field is not applicable or no value exists, explicitly specify 'None' or 'Not applicable'. Empty fields are not allowed.

### QA Reference

- Purpose: Links the Layout to QA checks required for validation.
- Required: Yes.
- Fill rule: Reference approved QA rule IDs, QA checklist names or validation documents. If the field is not applicable or no value exists, explicitly specify 'None' or 'Not applicable'. Empty fields are not allowed.

### Version

- Purpose: Tracks the version of the Layout definition.
- Required: Yes.
- Fill rule: Use Major.Minor. Minor means clarification without changing the Layout purpose. Major means a change of purpose, structure, or required Layout elements.




