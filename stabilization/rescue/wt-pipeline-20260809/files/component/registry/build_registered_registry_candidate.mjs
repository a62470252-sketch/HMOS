import crypto from "node:crypto";
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { FileBlob, SpreadsheetFile } from "@oai/artifact-tool";

const HOLSTORY_SOURCE_EVIDENCE_SHA256 = "C84C75C0C0BFE51FCAACA30230232A808E557107D562C68CE4C94998D9FBF7B6";
const holstorySourceEvidencePath = process.env.HOLSTORY_SOURCE_EVIDENCE_PATH;
if (!holstorySourceEvidencePath) {
  throw new Error("HOLSTORY_SOURCE_EVIDENCE_PATH is required; no fallback is permitted");
}
const { readFile: readHolstorySourceEvidence } = await import("node:fs/promises");
const { createHash: createHolstoryEvidenceHash } = await import("node:crypto");
const holstorySourceEvidenceBytes = await readHolstorySourceEvidence(holstorySourceEvidencePath);
const holstorySourceEvidenceSha256 = createHolstoryEvidenceHash("sha256")
  .update(holstorySourceEvidenceBytes)
  .digest("hex")
  .toUpperCase();
if (holstorySourceEvidenceSha256 !== HOLSTORY_SOURCE_EVIDENCE_SHA256) {
  throw new Error(`Source evidence hash mismatch: ${holstorySourceEvidenceSha256}`);
}
const holstorySourceEvidence = JSON.parse(holstorySourceEvidenceBytes.toString("utf8"));
const holstoryExpectedArtworkIds = ["396", "510", "512", "518", "525", "598", "966", "1042", "1043", "1047", "1048", "1050", "1101", "1136", "2008"];
if (!Array.isArray(holstorySourceEvidence.rows) || holstorySourceEvidence.rows.length !== 15) {
  throw new Error("Source evidence must contain exactly 15 rows");
}
const holstorySourceEvidenceRowsByArtworkId = new Map(
  holstorySourceEvidence.rows.map((row) => [String(row.artwork_id), row]),
);
const holstoryActualArtworkIds = [...holstorySourceEvidenceRowsByArtworkId.keys()].sort((a, b) => Number(a) - Number(b));
const holstoryExpectedSortedIds = [...holstoryExpectedArtworkIds].sort((a, b) => Number(a) - Number(b));
if (JSON.stringify(holstoryActualArtworkIds) !== JSON.stringify(holstoryExpectedSortedIds)) {
  throw new Error("Source evidence artwork IDs do not match the confirmed 15-ID scope");
}
for (const row of holstorySourceEvidence.rows) {
  const sellerArticle = String(row.seller_article ?? "");
  if (!/^\u041a\u0418\d+\(35\u044544\)$/u.test(sellerArticle)) {
    throw new Error(`Invalid exact seller article for artwork ${row.artwork_id}: ${sellerArticle}`);
  }
  if (sellerArticle.includes("x") || sellerArticle.includes("\u00d7")) {
    throw new Error(`Forbidden seller-article substitution for artwork ${row.artwork_id}`);
  }
  if (row.identity_match !== "EXACT_UNICODE_CODEPOINT_MATCH" || row.status !== "IN_STORE_WB_ASSIGNED") {
    throw new Error(`Unconfirmed store identity for artwork ${row.artwork_id}`);
  }
  if (!/^\d+$/.test(String(row.store_source?.wb_article ?? ""))) {
    throw new Error(`Missing WB article for artwork ${row.artwork_id}`);
  }
  if (!/^\d{13}$/.test(String(row.store_source?.barcode ?? ""))) {
    throw new Error(`Invalid barcode for artwork ${row.artwork_id}`);
  }
}

const SCRIPT_DIR = path.dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = path.resolve(SCRIPT_DIR, "../../../..");
const PIPELINE_DIR = path.resolve(SCRIPT_DIR, "../pipeline");
const OUTPUT_DIR = path.join(
  REPO_ROOT,
  "outputs/019fe1e1-b856-7020-89d0-4b8a1c1ca56f/registry_registration",
);
const QA_DIR = path.join(OUTPUT_DIR, "_qa");
const ROOT_REGISTRY = path.join(REPO_ROOT, "registry/HMOS_Product_Master_Registry_v1.1.xlsx");
const BASE_REGISTRY = path.join(
  REPO_ROOT,
  "outputs/019fe1e1-b856-7020-89d0-4b8a1c1ca56f/registry_reconciliation/HMOS_Product_Master_Registry_reconciled_candidate_v1.2.xlsx",
);
const READINESS_PATH = path.join(PIPELINE_DIR, "pilot_product_data_readiness_v0.1.json");
const CONFIRMATION_PATH = path.join(PIPELINE_DIR, "corporate_registration_confirmation_14_v1.0.json");
const PROPOSAL_PATH = path.join(PIPELINE_DIR, "corporate_registration_proposal_14_candidate_v0.1.json");
const OUTPUT_XLSX = path.join(OUTPUT_DIR, "HMOS_Product_Master_Registry_registered_candidate_v1.3.xlsx");
const OUTPUT_QA = path.join(OUTPUT_DIR, "HMOS_Product_Master_Registry_registered_candidate_v1.3_QA.json");
const MAPPING_CATALOG = path.join(PIPELINE_DIR, "artwork_product_sku_mapping_registration_candidate_v1.0.json");

const ROOT_SHA = "9F4A2900EDD02D2EF97B3318E59BA731A782BDB9AF234B12BD72AC00F207DCA9";
const BASE_SHA = "5B9697E9FA10B6D405B670CAC718925230FDB646705D80A014BDA24E0A41A425";
const READINESS_SHA = "9684BEE5E6281E49F4DD730D675115C82FEAEFE8047C2BDA034A57904B683707";
const ALL_IDS = [518, 510, 525, 512, 966, 1101, 2008, 1136, 396, 598, 1048, 1042, 1047, 1050, 1043];
const REGISTRATION_IDS = ALL_IDS.filter((id) => id !== 525);
const PROFILE_BY_ARTWORK = new Map([
  ...[518, 510, 525, 512, 966].map((id) => [id, "GP-CEREMONIAL-FIGURE-01"]),
  ...[1101, 2008, 1136, 396, 598].map((id) => [id, "GP-LIGHT-LARGE-FLORAL-01"]),
  ...[1048, 1042, 1047, 1050, 1043].map((id) => [id, "GP-URBAN-REFLECTIONS-01"]),
]);
const ALLOWED_PREFIXES = new Set(["\u041A\u0418", "\u041A\u0422", "\u041A\u0418\u0414"]);
const AUTH_DATE = new Date("2026-08-09T00:00:00.000Z");
const PRODUCT_AUTH = "HOLSTORY 14-artwork Product Registration Authorization 2026-08-09";
const SKU_AUTH = "HOLSTORY 14-artwork SKU Creation Authorization 2026-08-09";
const VERIFIED_AUTH = "HOLSTORY 14-artwork Verified Transition Authorization 2026-08-09";
const APPROVED_AUTH = "HOLSTORY 14-artwork Approved Transition Authorization 2026-08-09";

function assert(condition, message) {
  if (!condition) throw new Error(message);
}

function pad(value, width) {
  return String(value).padStart(width, "0");
}

function sha256(bytes) {
  return crypto.createHash("sha256").update(bytes).digest("hex").toUpperCase();
}

async function sha256File(target) {
  return sha256(await fs.readFile(target));
}

function repoRelative(target) {
  return path.relative(REPO_ROOT, target).split(path.sep).join("/");
}

async function saveRender(workbook, sheetName, range, fileName, scale) {
  const image = await workbook.render({ sheetName, range, scale, format: "png" });
  const bytes = new Uint8Array(await image.arrayBuffer());
  const target = path.join(QA_DIR, fileName);
  await fs.writeFile(target, bytes);
  return {
    sheet: sheetName,
    range,
    path: repoRelative(target),
    size_bytes: bytes.byteLength,
    repository_included: false,
  };
}

function parseOperationalRecord(record) {
  const artworkId = Number(record.artwork_id);
  const operational = record.operational_35x44_record;
  const operationalSellerArticle = String(operational.seller_article || "");
  const sourceEvidenceRecord = holstorySourceEvidenceRowsByArtworkId.get(String(artworkId));
  assert(sourceEvidenceRecord, `Missing source evidence for artwork ${artworkId}`);
  const sellerArticle = String(sourceEvidenceRecord.seller_article || "");
  assert(operationalSellerArticle === sellerArticle, `Readiness/source seller-article mismatch for artwork ${artworkId}`);
  assert(String(operational.wb_article || "") === String(sourceEvidenceRecord.store_source?.wb_article ?? ""), `Readiness/source WB-article mismatch for artwork ${artworkId}`);
  assert(String(operational.barcode || "") === String(sourceEvidenceRecord.store_source?.barcode ?? ""), `Readiness/source barcode mismatch for artwork ${artworkId}`);
  const match = sellerArticle.match(/^([^\d]+)(\d+)\((\d+)х(\d+)\)$/u);
  assert(match, `Unparseable seller article for artwork ${artworkId}: ${sellerArticle}`);
  const prefix = match[1].trim();
  const articleArtworkId = Number(match[2]);
  const widthCm = Number(match[3]);
  const heightCm = Number(match[4]);
  assert(ALLOWED_PREFIXES.has(prefix), `Unapproved artwork type prefix ${prefix}`);
  assert(articleArtworkId === artworkId, `Seller article artwork mismatch for ${artworkId}`);
  assert(widthCm === 35 && heightCm === 44, `Unexpected initial size for ${artworkId}`);
  assert(record.source_image?.source_exists === true, `Source image missing for ${artworkId}`);
  assert(record.source_image?.sha256, `Source hash missing for ${artworkId}`);
  return {
    artworkId,
    prefix,
    businessProductCode: sellerArticle.slice(0, sellerArticle.indexOf("(")),
    businessSkuArticle: sellerArticle,
    operationalSellerArticle: sellerArticle,
    wbArticle: String(sourceEvidenceRecord.store_source?.wb_article ?? ""),
    barcode: String(sourceEvidenceRecord.store_source?.barcode ?? ""),
    widthCm,
    heightCm,
    wrapCm: 1,
    frontWidthCm: 33,
    frontHeightCm: 42,
    packageWidthCm: Number(operational.package_width_cm),
    packageLengthCm: Number(operational.package_length_cm),
    packageHeightCm: Number(operational.package_height_cm),
    weightKg: Number(operational.weight_kg),
    sourceSha256: String(record.source_image.sha256).toUpperCase(),
    profileId: PROFILE_BY_ARTWORK.get(artworkId),
  };
}

await fs.mkdir(QA_DIR, { recursive: true });
const sourceStatsBefore = {
  root: await fs.stat(ROOT_REGISTRY),
  base: await fs.stat(BASE_REGISTRY),
};
assert((await sha256File(ROOT_REGISTRY)) === ROOT_SHA, "Corporate root registry hash mismatch");
assert((await sha256File(BASE_REGISTRY)) === BASE_SHA, "Reconciled base registry hash mismatch");
assert((await sha256File(READINESS_PATH)) === READINESS_SHA, "Product readiness hash mismatch");

const readiness = JSON.parse(await fs.readFile(READINESS_PATH, "utf8"));
const confirmation = JSON.parse(await fs.readFile(CONFIRMATION_PATH, "utf8"));
const proposal = JSON.parse(await fs.readFile(PROPOSAL_PATH, "utf8"));
assert(
  confirmation.artifact_status === "CONFIRMED_FOR_ISOLATED_CANDIDATE_BUILD",
  "Owner registration confirmation is missing",
);
assert(
  JSON.stringify(confirmation.scope.exact_all_artwork_ids) === JSON.stringify(ALL_IDS),
  "Owner-confirmed artwork scope mismatch",
);
assert(confirmation.scope.artwork_id_966_required === true, "Artwork 966 must be present");
assert(confirmation.scope.artwork_id_965_forbidden === true, "Artwork 965 must be forbidden");
assert(
  confirmation.confirmed_identifier_model.first_variant_for_every_new_product === "VAR-0001",
  "First per-Product variant must be VAR-0001",
);
assert(proposal.governance?.requires_owner_confirmation === false, "Proposal must record owner confirmation");

const operationalById = new Map(
  readiness.records.map(parseOperationalRecord).map((record) => [record.artworkId, record]),
);
assert(ALL_IDS.every((id) => operationalById.has(id)), "Exact 15 operational records are required");
assert(!operationalById.has(965), "Artwork 965 is forbidden");

const registered = REGISTRATION_IDS.map((artworkId, index) => {
  const sequence = index + 2;
  const evidence = operationalById.get(artworkId);
  return {
    ...evidence,
    sequence,
    productId: `PROD-${pad(sequence, 6)}`,
    passportId: `PASS-${pad(sequence, 6)}`,
    skuId: `SKU-${pad(sequence, 6)}`,
    variantCode: "VAR-0001",
  };
});
const mappingByArtwork = new Map([
  [525, {
    ...operationalById.get(525),
    sequence: 1,
    productId: "PROD-000001",
    passportId: "PASS-000001",
    skuId: "SKU-000001",
    variantCode: "VAR-0001",
  }],
  ...registered.map((record) => [record.artworkId, record]),
]);

const workbook = await SpreadsheetFile.importXlsx(await FileBlob.load(BASE_REGISTRY));
const idControl = workbook.worksheets.getItem("ID Control");
const currentControl = idControl.getRange("D5:E7").values;
assert(
  JSON.stringify(currentControl) === JSON.stringify([
    ["PROD-000002", "NOT RESERVED"],
    ["PASS-000002", "NOT RESERVED"],
    ["SKU-000002", "NOT RESERVED"],
  ]),
  `Fresh ID Control check failed: ${JSON.stringify(currentControl)}`,
);

const products = workbook.worksheets.getItem("Products");
products.getRange("A1").values = [["Products — Product Master Registry registration candidate v1.3"]];
products.getRange("A2").values = [["Candidate corporate table with fifteen Products; promotion requires owner acceptance of the output hash."]];
products.getRange("A6:J19").values = registered.map((record) => [
  record.productId,
  `HOLSTORY-PROD-${pad(record.sequence, 3)}`,
  record.businessProductCode,
  "Создан",
  AUTH_DATE,
  AUTH_DATE,
  "v1.0",
  PRODUCT_AUTH,
  "Company",
  "PASS",
]);
products.getRange("A6:J19").format.rowHeight = 30;

const passports = workbook.worksheets.getItem("Product Passports");
passports.getRange("A1").values = [["Product Passports — Product Master Registry registration candidate v1.3"]];
passports.getRange("A2").values = [["Candidate corporate table with fifteen approved Product Passports; promotion requires owner acceptance of the output hash."]];
passports.getRange("A6:W19").values = registered.map((record) => [
  record.passportId,
  `HOLSTORY-PASS-${pad(record.sequence, 3)}`,
  record.productId,
  record.businessProductCode,
  "BR-0001 — HOLSTORY",
  "CAT-0002 — Картины",
  "COL-0001 — Постоянный ассортимент",
  `Декоративная картина ${record.businessProductCode} на синтетическом холсте, натянутом на деревянный подрамник галерейным способом. Полный размер изображения 35 × 44 см включает непрерывный заворот изображения по 1 см с каждой стороны; видимая лицевая часть 33 × 42 см. Страна производства — Россия.`,
  "MAT-0001 — Холст синтетический",
  "SIZE-0004 — 35 × 44 см",
  null,
  null,
  "CTR-0001 — Россия",
  null,
  "Утверждён",
  AUTH_DATE,
  AUTH_DATE,
  "v1.2",
  APPROVED_AUTH,
  "Company",
  `corporate_registration_confirmation_14_v1.0.json; pilot_product_data_readiness_v0.1.json; source SHA-256 ${record.sourceSha256}`,
  AUTH_DATE,
  "PASS",
]);
passports.getRange("A6:W19").format.rowHeight = 74;

const skus = workbook.worksheets.getItem("SKUs");
skus.getRange("A1").values = [["SKUs — Product Master Registry registration candidate v1.3"]];
skus.getRange("A2").values = [["Candidate corporate table with one exact 35 × 44 cm SKU per Product; promotion requires owner acceptance of the output hash."]];
skus.getRange("A6:P19").values = registered.map((record) => [
  record.skuId,
  `HOLSTORY-SKU-${pad(record.sequence, 3)}`,
  record.productId,
  record.passportId,
  "VAR-0001",
  "SIZE-0004 — 35 × 44 см",
  null,
  null,
  "Текущий коммерческий размер",
  "Создан",
  AUTH_DATE,
  AUTH_DATE,
  "v1.0",
  SKU_AUTH,
  "Company",
  "PASS",
]);
skus.getRange("A6:P19").format.rowHeight = 30;

const ledger = workbook.worksheets.getItem("ID Ledger");
ledger.getRange("A1").values = [["ID Ledger — Product Master Registry registration candidate v1.3"]];
ledger.getRange("A2").values = [["Candidate append-only allocation ledger with forty-five assigned identifiers; source registries remain unchanged."]];
const ledgerRows = [];
let ledgerEntry = 4;
for (const record of registered) {
  for (const [objectType, corporateId, authorization] of [
    ["Product", record.productId, PRODUCT_AUTH],
    ["Product Passport", record.passportId, PRODUCT_AUTH],
    ["SKU", record.skuId, SKU_AUTH],
  ]) {
    ledgerRows.push([
      `LED-${pad(ledgerEntry, 6)}`,
      objectType,
      record.sequence,
      corporateId,
      "Assigned",
      AUTH_DATE,
      authorization,
      "Company",
    ]);
    ledgerEntry += 1;
  }
}
ledger.getRange("A8:H49").values = ledgerRows;
ledger.getRange("A8:H49").format.rowHeight = 30;

const history = workbook.worksheets.getItem("Change History");
history.getRange("A1").values = [["Change History — Product Master Registry registration candidate v1.3"]];
history.getRange("A2").values = [["Candidate append-only history with seventy-five complete registration events; source registries remain unchanged."]];
const historyRows = [];
let changeEvent = 6;
for (const record of registered) {
  historyRows.push(
    [`CHG-${pad(changeEvent++, 6)}`, AUTH_DATE, "Product", record.productId, "Create", "v1.0", PRODUCT_AUTH, "Company", PRODUCT_AUTH, null, "Создан", null, null, null],
    [`CHG-${pad(changeEvent++, 6)}`, AUTH_DATE, "Product Passport", record.passportId, "Create", "v1.0", PRODUCT_AUTH, "Company", PRODUCT_AUTH, null, "Заполняется", null, null, null],
    [`CHG-${pad(changeEvent++, 6)}`, AUTH_DATE, "Product Passport", record.passportId, "Status Transition", "v1.1", VERIFIED_AUTH, "Company", VERIFIED_AUTH, "Заполняется", "Проверен", null, null, null],
    [`CHG-${pad(changeEvent++, 6)}`, AUTH_DATE, "SKU", record.skuId, "Create", "v1.0", SKU_AUTH, "Company", SKU_AUTH, null, "Создан", record.productId, null, "VAR-0001"],
    [`CHG-${pad(changeEvent++, 6)}`, AUTH_DATE, "Product Passport", record.passportId, "Status Transition", "v1.2", APPROVED_AUTH, "Company", APPROVED_AUTH, "Проверен", "Утверждён", null, null, null],
  );
}
history.getRange("A10:N79").values = historyRows;
history.getRange("A10:N79").format.rowHeight = 30;

const mapping = workbook.worksheets.add("Artwork SKU Mapping");
mapping.showGridLines = false;
mapping.freezePanes.freezeRows(4);
mapping.getRange("A1:X1").merge();
mapping.getRange("A1").values = [["Artwork and Business SKU Mapping — registration candidate v1.3"]];
mapping.getRange("A1:X1").format = {
  fill: "#17365D",
  font: { bold: true, color: "#FFFFFF", size: 14 },
  horizontalAlignment: "left",
  verticalAlignment: "center",
};
mapping.getRange("A2:X2").merge();
mapping.getRange("A2").values = [["Business codes preserve the existing artwork type prefix and artwork number. Corporate IDs are hidden relational keys; full product dimensions include the continuous 1 cm gallery wrap."]];
mapping.getRange("A2:X2").format = {
  fill: "#FFF2CC",
  font: { bold: true, color: "#7F6000", size: 10 },
  wrapText: true,
  verticalAlignment: "center",
};
const mappingHeaders = [
  "Artwork Type", "Artwork Number", "Business Product Code", "Business SKU Article",
  "Product ID", "Passport ID", "SKU ID", "Variant Code", "Group Profile",
  "Full Width cm", "Full Height cm", "Wrap Edge cm", "Front Width cm", "Front Height cm",
  "Product Size Meaning", "Source SHA-256", "Operational Seller Article", "WB Article", "Barcode",
  "Package Width cm", "Package Length cm", "Package Height cm", "Weight kg", "Mapping Status",
];
mapping.getRange("A4:X4").values = [mappingHeaders];
mapping.getRange("A4:X4").format = {
  fill: "#0F6B78",
  font: { bold: true, color: "#FFFFFF", size: 10 },
  wrapText: true,
  verticalAlignment: "center",
};
const mappingRows = ALL_IDS.map((artworkId) => {
  const record = mappingByArtwork.get(artworkId);
  return [
    record.prefix,
    artworkId,
    null,
    null,
    record.productId,
    record.passportId,
    record.skuId,
    record.variantCode,
    record.profileId,
    record.widthCm,
    record.heightCm,
    record.wrapCm,
    null,
    null,
    "FULL_IMAGE_INCLUDES_1_CM_CONTINUOUS_WRAP",
    record.sourceSha256,
    record.operationalSellerArticle,
    record.wbArticle,
    record.barcode,
    record.packageWidthCm,
    record.packageLengthCm,
    record.packageHeightCm,
    record.weightKg,
    artworkId === 525
      ? "OWNER_CONFIRMED_EXISTING_CHAIN"
      : "CANDIDATE_PENDING_OWNER_HASH_ACCEPTANCE",
  ];
});
mapping.getRange("A5:X19").values = mappingRows;
mapping.getRange("C5").formulas = [["=A5&TEXT(B5,\"0\")"]];
mapping.getRange("C5:C19").fillDown();
mapping.getRange("D5").formulas = [["=C5&\"(\"&TEXT(J5,\"0\")&\"×\"&TEXT(K5,\"0\")&\")\""]];
mapping.getRange("D5:D19").fillDown();
mapping.getRange("M5").formulas = [["=J5-2*L5"]];
mapping.getRange("M5:M19").fillDown();
mapping.getRange("N5").formulas = [["=K5-2*L5"]];
mapping.getRange("N5:N19").fillDown();
mapping.getRange("A5:X19").format = {
  font: { color: "#1F2937", size: 10 },
  wrapText: true,
  verticalAlignment: "center",
  borders: { preset: "inside", style: "thin", color: "#D9E2F3" },
};
mapping.getRange("A5:X19").format.rowHeight = 34;
mapping.getRange("A5:A19").dataValidation = { rule: { type: "list", values: ["КИ", "КТ", "КИД"] } };
mapping.getRange("B5:B19").format.numberFormat = "0";
mapping.getRange("J5:N19").format.numberFormat = "0";
mapping.getRange("T5:V19").format.numberFormat = "0";
mapping.getRange("W5:W19").format.numberFormat = "0.0";
mapping.getRange("E5:H19").format.numberFormat = "@";
mapping.getRange("P5:S19").format.numberFormat = "@";
mapping.getRange("X5:X19").conditionalFormats.add("containsText", {
  text: "CONFIRMED",
  format: { fill: "#D9EAD3", font: { bold: true, color: "#1B5E20" } },
});
mapping.getRange("X5:X19").conditionalFormats.add("containsText", {
  text: "PENDING",
  format: { fill: "#FFF2CC", font: { bold: true, color: "#7F6000" } },
});
for (const [columns, width] of [
  ["A:A", 13], ["B:B", 14], ["C:C", 20], ["D:D", 24], ["E:H", 18],
  ["I:I", 33], ["J:N", 13], ["O:O", 39], ["P:P", 68], ["Q:Q", 25],
  ["R:S", 18], ["T:W", 14], ["X:X", 42],
]) mapping.getRange(columns).format.columnWidth = width;
mapping.getRange("A1:X1").format.rowHeight = 28;
mapping.getRange("A2:X2").format.rowHeight = 40;
mapping.getRange("A4:X4").format.rowHeight = 42;
mapping.getRange("A4:X19").format.borders = { preset: "outside", style: "medium", color: "#0F6B78" };

const readme = workbook.worksheets.getItem("README");
readme.getRange("A34:F34").merge();
readme.getRange("A34").values = [["REGISTRATION CANDIDATE v1.3 — PENDING OWNER HASH ACCEPTANCE"]];
readme.getRange("A34:F34").format = {
  fill: "#A55D16",
  font: { bold: true, color: "#FFFFFF", size: 12 },
  horizontalAlignment: "center",
  verticalAlignment: "center",
};
readme.getRange("B35:F40").merge(true);
readme.getRange("A35:B40").values = [
  ["Owner confirmation", "corporate_registration_confirmation_14_v1.0.json"],
  ["Candidate scope", "15 Products, 15 approved Passports, 15 exact 35 × 44 cm SKUs"],
  ["Business identity", "Exact type prefix + artwork number; size added only at SKU level"],
  ["Corporate identifiers", "Hidden relational keys; PROD/PASS/SKU 000001 through 000015"],
  ["Variant rule", "Per Product; every first registered size is VAR-0001"],
  ["Acceptance state", "QA candidate only; not canonical and not generator-bound"],
];
readme.getRange("A35:A40").format = { fill: "#E8EEF2", font: { bold: true, color: "#233746" } };
readme.getRange("B35:F40").format = { fill: "#FFF7E8", font: { color: "#4A3820", size: 9 }, wrapText: true };
readme.getRange("A34:F40").format.borders = { preset: "outside", style: "medium", color: "#A55D16" };
readme.getRange("A34:F34").format.rowHeight = 25;
readme.getRange("A35:F40").format.rowHeight = 28;

const productIds = products.getRange("A5:A19").values.flat();
const passportRows = passports.getRange("A5:W19").values;
const skuRows = skus.getRange("A5:P19").values;
assert(productIds.length === 15 && new Set(productIds).size === 15, "Product IDs are not exact and unique");
assert(passportRows.length === 15 && new Set(passportRows.map((row) => row[0])).size === 15, "Passport IDs are not exact and unique");
assert(skuRows.length === 15 && new Set(skuRows.map((row) => row[0])).size === 15, "SKU IDs are not exact and unique");
assert(skuRows.every((row) => row[4] === "VAR-0001"), "Every first Product variant must be VAR-0001");
assert(skuRows.every((row) => row[5] === "SIZE-0004 — 35 × 44 см"), "Every initial SKU must be exact 35 × 44 cm");

const ledgerValidation = ledger.getRange("I5:I49").values.flat().filter((value) => value !== null && value !== "");
assert(ledgerValidation.length === 45 && ledgerValidation.every((value) => value === "PASS"), "ID Ledger validation failed");
const nextIds = idControl.getRange("D5:E7").values;
assert(
  JSON.stringify(nextIds) === JSON.stringify([
    ["PROD-000016", "NOT RESERVED"],
    ["PASS-000016", "NOT RESERVED"],
    ["SKU-000016", "NOT RESERVED"],
  ]),
  `Post-registration ID Control mismatch: ${JSON.stringify(nextIds)}`,
);
const holstoryMappingSheet = workbook.worksheets.getItem("Artwork SKU Mapping");
for (let holstoryMappingRow = 5; holstoryMappingRow <= 19; holstoryMappingRow += 1) {
  const artworkId = String(holstoryMappingSheet.getRange(`B${holstoryMappingRow}`).values[0][0] ?? "");
  const sourceRow = holstorySourceEvidenceRowsByArtworkId.get(artworkId);
  assert(sourceRow, `Artwork SKU Mapping has an unconfirmed artwork ID: ${artworkId}`);
  const exactSellerArticle = String(sourceRow.seller_article);
  const exactBusinessProductCode = exactSellerArticle.slice(0, exactSellerArticle.indexOf("("));
  holstoryMappingSheet.getRange(`C${holstoryMappingRow}:D${holstoryMappingRow}`).values = [
    [exactBusinessProductCode, exactSellerArticle],
  ];
}
const rowValidationFormulas = workbook.worksheets
  .getItem("Row Validation")
  .getRange("D5:I49")
  .formulas;
assert(
  rowValidationFormulas.length === 45 &&
    rowValidationFormulas.every(
      (row) => row.length === 6 && row.every((formula) => typeof formula === "string" && formula.length > 0),
    ),
  "Row Validation formula coverage failed",
);
const validationSheet = workbook.worksheets.getItem("Validation");
const validationResults = validationSheet.getRange("C5:C18").values.flat().filter((value) => value !== null && value !== "");
assert(validationResults.length === 14 && validationResults.every((value) => value === "PASS"), "Global validation failed");
assert(validationSheet.getRange("B24").values[0][0] === "PASS", "Global validation overall is not PASS");
const variantRows = workbook.worksheets.getItem("Variant Code Control").getRange("A5:F19").values;
assert(variantRows.length === 15, "Variant Code Control must cover 15 Products");
assert(variantRows.every((row) => row[2] === "VAR-0002" && row[5] === "PASS"), "Per-Product Variant Code Control failed");
const mappingProducts = mapping.getRange("C5:C19").values.flat();
const mappingSkus = mapping.getRange("D5:D19").values.flat();
assert(mappingProducts.length === 15 && new Set(mappingProducts).size === 15, "Business Product codes are not unique");
assert(mappingSkus.length === 15 && new Set(mappingSkus).size === 15, "Business SKU articles are not unique");
assert(mapping.getRange("M5:M19").values.flat().every((value) => value === 33), "Front width must be 33 cm");
assert(mapping.getRange("N5:N19").values.flat().every((value) => value === 42), "Front height must be 42 cm");

const formulaErrors = await workbook.inspect({
  kind: "match",
  searchTerm: "#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A",
  options: { useRegex: true, maxResults: 300 },
  summary: "registered registry candidate formula error scan",
  maxChars: 12000,
});
assert(!/#REF!|#DIV\/0!|#VALUE!|#NAME\?|#N\/A/.test(formulaErrors.ndjson || ""), `Formula error scan failed: ${formulaErrors.ndjson}`);

const mappingInspection = await workbook.inspect({
  kind: "table",
  range: "Artwork SKU Mapping!A1:X19",
  include: "values,formulas",
  tableMaxRows: 19,
  tableMaxCols: 24,
  maxChars: 24000,
});
const renderSpecs = [
  ["README", "A1:F40", "final_01_README.png", 0.9],
  ["Products", "A1:J20", "final_02_Products.png", 0.8],
  ["Product Passports", "A1:W20", "final_03_Product_Passports.png", 0.5],
  ["SKUs", "A1:P20", "final_04_SKUs.png", 0.65],
  ["ID Ledger", "A1:I50", "final_05_ID_Ledger.png", 0.75],
  ["ID Control", "A1:E7", "final_06_ID_Control.png", 1],
  ["Change History", "A1:N79", "final_07_Change_History.png", 0.55],
  ["Row Validation", "A1:I50", "final_08_Row_Validation.png", 0.75],
  ["Validation", "A1:D24", "final_09_Validation.png", 1],
  ["Variant Code Control", "A1:F20", "final_10_Variant_Code_Control.png", 0.9],
  ["Artwork SKU Mapping", "A1:X20", "final_11_Artwork_SKU_Mapping.png", 0.5],
];
const renderEvidence = [];
for (const spec of renderSpecs) renderEvidence.push(await saveRender(workbook, ...spec));

const exported = await SpreadsheetFile.exportXlsx(workbook);
await exported.save(OUTPUT_XLSX);
const outputSha = await sha256File(OUTPUT_XLSX);
const sourceStatsAfter = {
  root: await fs.stat(ROOT_REGISTRY),
  base: await fs.stat(BASE_REGISTRY),
};
assert(
  sourceStatsAfter.root.size === sourceStatsBefore.root.size && sourceStatsAfter.root.mtimeMs === sourceStatsBefore.root.mtimeMs,
  "Corporate root registry changed during candidate build",
);
assert(
  sourceStatsAfter.base.size === sourceStatsBefore.base.size && sourceStatsAfter.base.mtimeMs === sourceStatsBefore.base.mtimeMs,
  "Reconciled base registry changed during candidate build",
);

const mappings = ALL_IDS.map((artworkId) => {
  const record = mappingByArtwork.get(artworkId);
  return {
    artwork_id: artworkId,
    artwork_type: record.prefix,
    business_product_code: record.businessProductCode,
    business_sku_article: record.businessSkuArticle,
    product_id: record.productId,
    passport_id: record.passportId,
    sku_id: record.skuId,
    variant_code: record.variantCode,
    profile_id: record.profileId,
    source_sha256: record.sourceSha256,
    full_size_cm: "35×44",
    wrap_edge_cm_each_side: 1,
    front_visible_size_cm: "33×42",
    mapping_status: artworkId === 525
      ? "OWNER_CONFIRMED_EXISTING_CHAIN"
      : "CANDIDATE_PENDING_OWNER_OUTPUT_HASH_ACCEPTANCE",
  };
});
const mappingCatalog = {
  schema_version: "1.0-candidate",
  artifact_type: "HOLSTORY_ARTWORK_PRODUCT_SKU_MAPPING_REGISTRATION_CANDIDATE",
  artifact_status: "CANDIDATE_PENDING_OWNER_OUTPUT_HASH_ACCEPTANCE",
  project_knowledge_status: "ENGINEERING_CANDIDATE_REVIEW_REQUIRED",
  registered_candidate: { path: repoRelative(OUTPUT_XLSX), sha256: outputSha },
  scope: { profile_count: 3, artwork_count: 15, exact_artwork_ids: ALL_IDS, artwork_id_966_required: true, artwork_id_965_forbidden: true },
  identifier_policy: { business_codes_are_primary_for_people_and_channels: true, corporate_ids_are_hidden_relational_keys: true, variant_scope: "PER_PRODUCT", first_variant: "VAR-0001" },
  mappings,
  gates: { product_mapping_candidate_count: 15, owner_confirmed_mapping_count: 1, pending_owner_hash_acceptance_count: 14, release_allowed_count: 0, wb_package_ready_count: 0 },
  no_source_registry_overwrite: true,
};
await fs.writeFile(MAPPING_CATALOG, JSON.stringify(mappingCatalog, null, 2) + "\n", "utf8");

const qa = {
  schema_version: "1.0",
  artifact_type: "HOLSTORY_REGISTERED_REGISTRY_CANDIDATE_QA",
  artifact_status: "CANDIDATE_QA_PASS_PENDING_OWNER_OUTPUT_HASH_ACCEPTANCE",
  output: { path: repoRelative(OUTPUT_XLSX), sha256: outputSha, size_bytes: (await fs.stat(OUTPUT_XLSX)).size },
  sources: [
    { path: repoRelative(ROOT_REGISTRY), sha256: ROOT_SHA, unchanged_by_build: true },
    { path: repoRelative(BASE_REGISTRY), sha256: BASE_SHA, unchanged_by_build: true },
    { path: repoRelative(READINESS_PATH), sha256: READINESS_SHA },
    { path: repoRelative(CONFIRMATION_PATH), sha256: await sha256File(CONFIRMATION_PATH) },
    { path: repoRelative(PROPOSAL_PATH), sha256: await sha256File(PROPOSAL_PATH) },
  ],
  registration: {
    product_count: 15,
    approved_passport_count: 15,
    sku_count: 15,
    id_ledger_entry_count: 45,
    change_history_event_count: 75,
    business_mapping_count: 15,
    all_current_type_prefixes: [...new Set(ALL_IDS.map((id) => mappingByArtwork.get(id).prefix))],
    all_new_first_variants: "VAR-0001",
    exact_initial_size: "35×44 cm full image including 1 cm continuous wrap",
    front_visible_size: "33×42 cm",
  },
  acceptance: {
    id_ledger_validation: "45/45 PASS",
    row_validation: "45/45 PASS",
    global_validation: "14/14 PASS",
    global_validation_overall: "PASS",
    variant_code_control: "15/15 PASS",
    formula_error_scan: "PASS",
    next_identifiers: nextIds.map((row) => row[0]),
    mapping_inspection: mappingInspection.ndjson,
  },
  render_evidence: renderEvidence,
  source_registries_unchanged: true,
  user_output_hash_acceptance_required_before_canonical_or_generator_binding: true,
  release_allowed: false,
  wb_package_ready: false,
};
await fs.writeFile(OUTPUT_QA, JSON.stringify(qa, null, 2) + "\n", "utf8");

console.log(JSON.stringify({
  output_xlsx: repoRelative(OUTPUT_XLSX),
  output_sha256: outputSha,
  output_size_bytes: qa.output.size_bytes,
  qa_report: repoRelative(OUTPUT_QA),
  mapping_catalog: repoRelative(MAPPING_CATALOG),
  products: 15,
  passports: 15,
  skus: 15,
  validation: "45/45 row; 14/14 global; 15/15 variant PASS",
  next_identifiers: nextIds.map((row) => row[0]),
  source_registries_unchanged: true,
  owner_output_hash_acceptance_required: true,
}, null, 2));
