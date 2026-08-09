import fs from "node:fs/promises";
import path from "node:path";
import crypto from "node:crypto";
import { SpreadsheetFile } from "@oai/artifact-tool";

const REPO_ROOT = path.resolve(process.env.HOLSTORY_REPO_ROOT || process.cwd());
const [rootSourceArg, controlSourceArg, outputDirArg] = process.argv.slice(2);
const ROOT_SOURCE = path.resolve(
  rootSourceArg ||
    path.join(REPO_ROOT, "registry", "HMOS_Product_Master_Registry_v1.1.xlsx"),
);
const CONTROL_SOURCE = path.resolve(
  controlSourceArg ||
    path.join(
      REPO_ROOT,
      "HOLSTORY_AI_KNOWLEDGE",
      "08_PRODUCT_DATA",
      "Approved",
      "HMOS_Product_Master_Registry_v1.1.xlsx",
    ),
);
const ROOT_SHA = "9F4A2900EDD02D2EF97B3318E59BA731A782BDB9AF234B12BD72AC00F207DCA9";
const CONTROL_SHA = "1674501347DF754746D3B54EA1450FE265B6DD5BA2BF1DCC99EED4FFB286D9CA";
const OUTPUT_DIR = path.resolve(
  outputDirArg ||
    path.join(
      REPO_ROOT,
      "outputs",
      "019fe1e1-b856-7020-89d0-4b8a1c1ca56f",
      "registry_reconciliation",
    ),
);
const QA_DIR = path.join(OUTPUT_DIR, "_qa");
const OUTPUT_XLSX = path.join(OUTPUT_DIR, "HMOS_Product_Master_Registry_reconciled_candidate_v1.2.xlsx");
const OUTPUT_QA = path.join(OUTPUT_DIR, "HMOS_Product_Master_Registry_reconciled_candidate_v1.2_QA.json");

function sha256(bytes) {
  return crypto.createHash("sha256").update(bytes).digest("hex").toUpperCase();
}

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

function repoRelative(filePath) {
  return path.relative(REPO_ROOT, filePath).split(path.sep).join("/");
}

function cellMatrix(range) {
  const values = range.values || [];
  const formulas = range.formulas || [];
  const rows = Math.max(values.length, formulas.length);
  const cols = Math.max(
    0,
    ...values.map((row) => row?.length || 0),
    ...formulas.map((row) => row?.length || 0),
  );
  const matrix = [];
  for (let r = 0; r < rows; r += 1) {
    const row = [];
    for (let c = 0; c < cols; c += 1) {
      const formula = formulas?.[r]?.[c];
      const value = values?.[r]?.[c];
      row.push(
        typeof formula === "string" && formula.startsWith("=")
          ? formula
          : (value ?? null),
      );
    }
    matrix.push(row);
  }
  return matrix;
}

async function loadOnce(filePath, expectedSha) {
  const statBefore = await fs.stat(filePath);
  const bytes = await fs.readFile(filePath);
  const observedSha = sha256(bytes);
  assert(
    observedSha === expectedSha,
    `Source hash mismatch for ${filePath}: ${observedSha}`,
  );
  const arrayBuffer = bytes.buffer.slice(
    bytes.byteOffset,
    bytes.byteOffset + bytes.byteLength,
  );
  const workbook = await SpreadsheetFile.importXlsx(arrayBuffer);
  return { workbook, bytes, observedSha, statBefore };
}

async function saveRender(workbook, sheetName, range, fileName, scale = 1) {
  const blob = await workbook.render({
    sheetName,
    range,
    scale,
    format: "png",
  });
  const bytes = new Uint8Array(await blob.arrayBuffer());
  const target = path.join(QA_DIR, fileName);
  await fs.writeFile(target, bytes);
  return {
    sheet: sheetName,
    range,
    path: repoRelative(target),
    size_bytes: bytes.byteLength,
  };
}

await fs.mkdir(QA_DIR, { recursive: true });

const rootLoaded = await loadOnce(ROOT_SOURCE, ROOT_SHA);
const donorLoaded = await loadOnce(CONTROL_SOURCE, CONTROL_SHA);
const target = rootLoaded.workbook;
const donor = donorLoaded.workbook;

const sourceRenders = [];
sourceRenders.push(
  await saveRender(target, "Validation", "A1:D20", "source_root_validation.png", 1),
);
sourceRenders.push(
  await saveRender(
    donor,
    "Variant Code Control",
    "A1:F15",
    "source_donor_variant_code_control.png",
    1,
  ),
);

const donorVariant = donor.worksheets.getItem("Variant Code Control");
const donorVariantUsed = donorVariant.getUsedRange(true);
const variantMatrix = cellMatrix(donorVariantUsed);
assert(variantMatrix.length >= 204, "Donor Variant Code Control is incomplete");
assert(variantMatrix[0].length >= 6, "Donor Variant Code Control has fewer than 6 columns");

const targetVariant = target.worksheets.add("Variant Code Control");
const targetVariantRange = targetVariant.getRangeByIndexes(
  0,
  0,
  variantMatrix.length,
  variantMatrix[0].length,
);
targetVariantRange.formulas = variantMatrix;
targetVariant.getRange("A1:F1").merge();
targetVariant.getRange("A2:F2").merge();
targetVariant.getRange("A3:F3").merge();
targetVariant.getRange("A1").values = [["Variant Code Control"]];
targetVariant.getRange("A2").values = [[
  "Sequential product-local Variant Code allocation for the reconciled registry candidate."
]];
targetVariant.getRange("A3").values = [[
  "PASS requires one populated SKU Variant Code and one complete immutable SKU Create event per assignment, with no mutation."
]];
targetVariant.getRange("A4:F4").values = [[
  "Product ID",
  "Assigned SKU Variant Count",
  "Next Candidate Variant Code",
  "Allocation State",
  "Assigned Create Events",
  "History Validation",
]];
targetVariant.getRange("B5").formulas = [[
  "=IF(A5=\"\",\"\",COUNTIFS('SKUs'!$C$5:$C$204,A5,'SKUs'!$E$5:$E$204,\"<>\"))"
]];
targetVariant.getRange("B5:B204").fillDown();
targetVariant.showGridLines = false;
targetVariant.freezePanes.freezeRows(4);

targetVariant.getRange("A1:F1").format = {
  fill: "#172A3A",
  font: { bold: true, color: "#FFFFFF", size: 14 },
  verticalAlignment: "center",
};
targetVariant.getRange("A2:F3").format = {
  fill: "#EAF0F4",
  font: { color: "#233746", size: 10 },
  wrapText: true,
  verticalAlignment: "top",
};
targetVariant.getRange("A4:F4").format = {
  fill: "#315B68",
  font: { bold: true, color: "#FFFFFF" },
  wrapText: true,
  verticalAlignment: "center",
};
targetVariant.getRange("A5:F204").format = {
  font: { color: "#1C2830", size: 10 },
  borders: { preset: "inside", style: "thin", color: "#D8E0E5" },
  verticalAlignment: "center",
};
targetVariant.getRange("A1:F204").format.borders = {
  preset: "outside",
  style: "thin",
  color: "#9FB0BA",
};
targetVariant.getRange("A:A").format.columnWidth = 19;
targetVariant.getRange("B:B").format.columnWidth = 24;
targetVariant.getRange("C:C").format.columnWidth = 25;
targetVariant.getRange("D:D").format.columnWidth = 18;
targetVariant.getRange("E:E").format.columnWidth = 42;
targetVariant.getRange("F:F").format.columnWidth = 12;
targetVariant.getRange("A1:F1").format.rowHeight = 26;
targetVariant.getRange("A2:F3").format.rowHeight = 36;
targetVariant.getRange("A4:F4").format.rowHeight = 42;

targetVariant.getRange("F5:F204").conditionalFormats.add("containsText", {
  text: "PASS",
  format: { fill: "#D9EAD3", font: { bold: true, color: "#1B5E20" } },
});
targetVariant.getRange("F5:F204").conditionalFormats.add("containsText", {
  text: "FAIL",
  format: { fill: "#F4CCCC", font: { bold: true, color: "#9C1C1C" } },
});

const donorValidation = donor.worksheets.getItem("Validation");
const donorValidationTailRange = donorValidation.getRange("A15:D24");
const donorValidationTailValues = donorValidationTailRange.values;
const donorValidationCheckFormulas = donorValidation.getRange("C15:C18").formulas;
const donorValidationSummaryFormulas = donorValidation.getRange("B22:B24").formulas;
assert(donorValidationTailValues.length === 10, "Donor validation tail must have 10 rows");

const validation = target.worksheets.getItem("Validation");
validation.getRange("A15:D24").clear({ applyTo: "all" });
validation.getRange("A15:D24").values = donorValidationTailValues;
validation.getRange("C15:C18").formulas = donorValidationCheckFormulas;
validation.getRange("B22:B24").formulas = donorValidationSummaryFormulas;
validation.getRange("A15:D18").format = {
  fill: "#F5F8FA",
  font: { color: "#1C2830", size: 10 },
  borders: { preset: "inside", style: "thin", color: "#D8E0E5" },
  wrapText: true,
  verticalAlignment: "center",
};
validation.getRange("A20:B20").format = {
  fill: "#315B68",
  font: { bold: true, color: "#FFFFFF" },
};
validation.getRange("A21:B24").format = {
  fill: "#EEF3F6",
  font: { color: "#1C2830" },
  borders: { preset: "inside", style: "thin", color: "#D8E0E5" },
};
validation.getRange("C15:C18").conditionalFormats.add("containsText", {
  text: "PASS",
  format: { fill: "#D9EAD3", font: { bold: true, color: "#1B5E20" } },
});
validation.getRange("C15:C18").conditionalFormats.add("containsText", {
  text: "FAIL",
  format: { fill: "#F4CCCC", font: { bold: true, color: "#9C1C1C" } },
});

const readme = target.worksheets.getItem("README");
readme.getRange("A28:F32").clear({ applyTo: "all" });
readme.getRange("A28:F28").merge();
readme.getRange("A28").values = [["RECONCILIATION CANDIDATE - NOT YET CANONICAL"]];
readme.getRange("A28:F28").format = {
  fill: "#A55D16",
  font: { bold: true, color: "#FFFFFF", size: 12 },
  horizontalAlignment: "center",
  verticalAlignment: "center",
};
readme.getRange("A29:B32").values = [
  ["Corporate data source SHA-256", ROOT_SHA],
  ["Control logic donor SHA-256", CONTROL_SHA],
  ["Authority state", "Candidate pending acceptance and explicit approval"],
  ["Artwork mapping", "Not contained here; separate mapping approval required"],
];
readme.getRange("A29:A32").format = {
  fill: "#E8EEF2",
  font: { bold: true, color: "#233746" },
};
readme.getRange("B29:B32").format = {
  fill: "#FFF7E8",
  font: { color: "#4A3820", size: 9 },
  wrapText: true,
};
readme.getRange("A28:F32").format.borders = {
  preset: "outside",
  style: "medium",
  color: "#A55D16",
};
readme.getRange("A29:A32").format.columnWidth = 28;
readme.getRange("B29:B32").format.columnWidth = 70;
readme.getRange("A28:F28").format.rowHeight = 25;
readme.getRange("A29:B32").format.rowHeight = 28;

const products = target.worksheets.getItem("Products").getRange("A5:J5").values[0];
const passport = target.worksheets.getItem("Product Passports").getRange("A5:W5").values[0];
const sku = target.worksheets.getItem("SKUs").getRange("A5:P5").values[0];
const nextIds = target.worksheets.getItem("ID Control").getRange("D5:E7").values;
const history = target.worksheets.getItem("Change History").getRange("A5:N9").values;

assert(products[0] === "PROD-000001", "PROD-000001 missing");
assert(passport[0] === "PASS-000001", "PASS-000001 missing");
assert(passport[2] === "PROD-000001", "Passport Product link mismatch");
assert(passport[14] === "Утверждён", "Passport is not Approved/Утверждён");
assert(passport[17] === "v1.2", "Passport is not v1.2");
assert(sku[0] === "SKU-000001", "SKU-000001 missing");
assert(sku[2] === "PROD-000001", "SKU Product link mismatch");
assert(sku[3] === "PASS-000001", "SKU Passport link mismatch");
assert(sku[4] === "VAR-0001", "SKU Variant Code mismatch");
assert(String(sku[5]).includes("35 × 44"), "SKU physical size mismatch");
assert(
  JSON.stringify(nextIds) === JSON.stringify([
    ["PROD-000002", "NOT RESERVED"],
    ["PASS-000002", "NOT RESERVED"],
    ["SKU-000002", "NOT RESERVED"],
  ]),
  "Next identifier controls mismatch",
);
assert(
  history.some((row) => row[2] === "SKU" && row[3] === "SKU-000001" && row[4] === "Create"),
  "SKU Create event missing",
);
assert(
  history.some((row) => row[3] === "PASS-000001" && row[5] === "v1.2"),
  "Passport v1.2 approval history missing",
);

const variantInspection = await target.inspect({
  kind: "table",
  range: "Variant Code Control!A1:F12",
  include: "values,formulas",
  tableMaxRows: 12,
  tableMaxCols: 6,
  maxChars: 12000,
});
const forcedInspection = await target.inspect({
  kind: "table",
  range: "Validation!A1:D24",
  include: "values,formulas",
  tableMaxRows: 24,
  tableMaxCols: 4,
  maxChars: 12000,
});
const validationResults = validation.getRange("C5:C18").values.flat();
const validationOverall = validation.getRange("B24").values[0][0];
const variantDiagnosticValues = targetVariant.getRange("A4:F12").values;
const variantDiagnosticFormulas = targetVariant.getRange("A4:F12").formulas;
const populatedValidationResults = validationResults.filter(
  (value) => value !== null && value !== "",
);
assert(
  populatedValidationResults.length === 14,
  `Expected 14 validation results, received ${populatedValidationResults.length}`,
);
assert(
  populatedValidationResults.every((value) => value === "PASS"),
  `Validation checks are not all PASS: ${JSON.stringify({
    validation_results: populatedValidationResults,
    variant_values: variantDiagnosticValues,
    variant_formulas: variantDiagnosticFormulas,
    variant_inspection: variantInspection.ndjson,
  })}`,
);
assert(validationOverall === "PASS", `Validation overall is ${validationOverall}`);

const variantStatus = targetVariant.getRange("F5").values[0][0];
assert(variantStatus === "PASS", `Variant Code Control F5 is ${variantStatus}`);

const formulaErrors = await target.inspect({
  kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A",
  options: { useRegex: true, maxResults: 300 },
  summary: "reconciled registry final formula error scan",
  maxChars: 12000,
});
const errorLines = (formulaErrors.ndjson || "")
  .split(/\r?\n/)
  .filter((line) => line.trim() && !line.includes('"count":0'));
assert(
  !/#REF!|#DIV\/0!|#VALUE!|#NAME\?|#N\/A/.test(formulaErrors.ndjson || ""),
  `Formula error scan found an Excel error: ${formulaErrors.ndjson}`,
);

const renderSpecs = [
  ["README", "A1:F32", "final_01_README.png", 0.9],
  ["Products", "A1:J8", "final_02_Products.png", 0.9],
  ["Product Passports", "A1:W8", "final_03_Product_Passports.png", 0.65],
  ["SKUs", "A1:P8", "final_04_SKUs.png", 0.75],
  ["ID Ledger", "A1:I12", "final_05_ID_Ledger.png", 0.9],
  ["ID Control", "A1:E7", "final_06_ID_Control.png", 1],
  ["Change History", "A1:N12", "final_07_Change_History.png", 0.75],
  ["Row Validation", "A1:I20", "final_08_Row_Validation.png", 0.9],
  ["Validation", "A1:D24", "final_09_Validation.png", 1],
  ["Variant Code Control", "A1:F15", "final_10_Variant_Code_Control.png", 1],
];

const finalRenders = [];
for (const [sheetName, range, fileName, scale] of renderSpecs) {
  finalRenders.push(await saveRender(target, sheetName, range, fileName, scale));
}

const exported = await SpreadsheetFile.exportXlsx(target);
const exportedBytes = exported instanceof Uint8Array
  ? exported
  : exported instanceof ArrayBuffer
    ? new Uint8Array(exported)
    : typeof exported?.arrayBuffer === "function"
      ? new Uint8Array(await exported.arrayBuffer())
      : exported?.data instanceof Uint8Array
        ? exported.data
        : exported?.bytes instanceof Uint8Array
          ? exported.bytes
          : null;

if (exportedBytes === null) {
  throw new TypeError(`Unsupported workbook export type: ${Object.prototype.toString.call(exported)}`);
}
const outputSha = sha256(exportedBytes);
await fs.writeFile(OUTPUT_XLSX, exportedBytes);

const rootStatAfter = await fs.stat(ROOT_SOURCE);
const controlStatAfter = await fs.stat(CONTROL_SOURCE);
assert(
  rootStatAfter.size === rootLoaded.statBefore.size &&
    rootStatAfter.mtimeMs === rootLoaded.statBefore.mtimeMs,
  "Root source metadata changed during build",
);
assert(
  controlStatAfter.size === donorLoaded.statBefore.size &&
    controlStatAfter.mtimeMs === donorLoaded.statBefore.mtimeMs,
  "Control donor metadata changed during build",
);

const qa = {
  schema_version: "1.0",
  artifact_type: "HOLSTORY_RECONCILED_REGISTRY_QA",
  artifact_status: "CANDIDATE_QA_PASS_PENDING_USER_APPROVAL",
  output: {
    path: repoRelative(OUTPUT_XLSX),
    sha256: outputSha,
    size_bytes: exportedBytes.byteLength,
  },
  sources: [
    {
      path: repoRelative(ROOT_SOURCE),
      sha256: rootLoaded.observedSha,
      unchanged_by_build: true,
    },
    {
      path: repoRelative(CONTROL_SOURCE),
      sha256: donorLoaded.observedSha,
      unchanged_by_build: true,
    },
  ],
  reconciliation: {
    corporate_data_from_root: true,
    variant_code_control_added_from_reviewed_donor_scope: true,
    additional_validation_checks_added: 4,
    full_validation_check_count: 14,
    artwork_525_mapping_added: false,
    generator_binding_changed: false,
    source_workbooks_overwritten: false,
  },
  acceptance: {
    product_id: products[0],
    passport_id: passport[0],
    passport_status: passport[14],
    passport_version: passport[17],
    sku_id: sku[0],
    variant_code: sku[4],
    sku_size: sku[5],
    next_identifiers: nextIds.map((row) => row[0]),
    validation_results: populatedValidationResults,
    validation_overall: validationOverall,
    variant_code_control_status: variantStatus,
    formula_error_scan: "PASS",
  },
  render_evidence: finalRenders,
  source_render_evidence: sourceRenders,
  user_approval_required_before_canonical_status: true,
};
await fs.writeFile(OUTPUT_QA, JSON.stringify(qa, null, 2) + "\n", "utf8");

console.log(JSON.stringify({
  output_xlsx: repoRelative(OUTPUT_XLSX),
  output_sha256: outputSha,
  output_size_bytes: exportedBytes.byteLength,
  qa_report: repoRelative(OUTPUT_QA),
  sheet_count: renderSpecs.length,
  validation_checks: populatedValidationResults.length,
  validation_overall: validationOverall,
  variant_code_control_status: variantStatus,
  formula_error_scan: "PASS",
  source_workbooks_unchanged: true,
  artwork_525_mapping_added: false,
}, null, 2));
