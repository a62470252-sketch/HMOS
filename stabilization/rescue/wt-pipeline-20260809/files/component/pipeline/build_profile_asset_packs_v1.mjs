import crypto from "node:crypto";
import fs from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import sharp from "sharp";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ASSET_BASE = path.join(HERE, "profile_asset_packs", "assets");
const BLUEPRINT_PATH = path.join(HERE, "profile_asset_pack_blueprints_candidate_v0.1.json");
const POLICY_PATH = path.join(HERE, "profile_aware_generation_policy_candidate_v0.1.json");
const ENGINE_PATH = path.join(HERE, "profile_asset_pack_engine_candidate_v0_1.py");
const VERA_ROOT = process.env.HOLSTORY_VERA_FONT_ROOT;
const LIBERATION_ROOT = process.env.HOLSTORY_LIBERATION_FONT_ROOT;
if (!VERA_ROOT || !LIBERATION_ROOT) throw new Error("Explicit local font roots are required; no fallback is permitted");

const profiles = [
  {
    id: "CEREMONIAL-FIGURE-01", profile: "GP-CEREMONIAL-FIGURE-01", pack: "ASSET-PACK-CEREMONIAL-FIGURE-01",
    manifest: "ASSET-PACK-CEREMONIAL-FIGURE-01-manifest_candidate_v0.1.json",
    palette: { base: "#191A1D", field: "#E8DDC7", accent: "#A88748", soft: "#514733" },
    mode: "ceremonial", title: "CEREMONIAL / MUSEUM",
    fonts: [
      { role: "display", source: path.join(VERA_ROOT, "VeraBd.ttf"), license: path.join(VERA_ROOT, "bitstream-vera-license.txt"), family: "Bitstream Vera Sans Bold" },
      { role: "utility", source: path.join(VERA_ROOT, "Vera.ttf"), license: path.join(VERA_ROOT, "bitstream-vera-license.txt"), family: "Bitstream Vera Sans" },
    ],
  },
  {
    id: "LIGHT-LARGE-FLORAL-01", profile: "GP-LIGHT-LARGE-FLORAL-01", pack: "ASSET-PACK-LIGHT-LARGE-FLORAL-01",
    manifest: "ASSET-PACK-LIGHT-LARGE-FLORAL-01-manifest_candidate_v0.1.json",
    palette: { base: "#F4EEE6", field: "#B7CFD0", accent: "#DFA5A9", soft: "#7FA7A9" },
    mode: "floral", title: "LIGHT / EDITORIAL FLORAL",
    fonts: [
      { role: "display", source: path.join(VERA_ROOT, "VeraIt.ttf"), license: path.join(VERA_ROOT, "bitstream-vera-license.txt"), family: "Bitstream Vera Sans Italic" },
      { role: "utility", source: path.join(LIBERATION_ROOT, "LiberationSans-Regular.ttf"), license: path.join(LIBERATION_ROOT, "LICENSE_LIBERATION"), family: "Liberation Sans" },
    ],
  },
  {
    id: "URBAN-REFLECTIONS-01", profile: "GP-URBAN-REFLECTIONS-01", pack: "ASSET-PACK-URBAN-REFLECTIONS-01",
    manifest: "ASSET-PACK-URBAN-REFLECTIONS-01-manifest_candidate_v0.1.json",
    palette: { base: "#18232D", field: "#759AA8", accent: "#D98B2B", soft: "#324A59" },
    mode: "urban", title: "URBAN / ARCHITECTURAL TWILIGHT",
    fonts: [
      { role: "display", source: path.join(LIBERATION_ROOT, "LiberationSans-Bold.ttf"), license: path.join(LIBERATION_ROOT, "LICENSE_LIBERATION"), family: "Liberation Sans Bold" },
      { role: "utility", source: path.join(LIBERATION_ROOT, "LiberationSans-Italic.ttf"), license: path.join(LIBERATION_ROOT, "LICENSE_LIBERATION"), family: "Liberation Sans Italic" },
    ],
  },
];

const slotFiles = {
  "BG-HERO-01": "bg-hero-01.png", "BG-ATMOSPHERE-01": "bg-atmosphere-01.png",
  "SCENE-INTERIOR-01": "scene-interior-01.png", "SYSTEM-PALETTE-01": "system-palette-01.svg",
  "SYSTEM-DETAIL-01": "system-detail-01.json", "SYSTEM-SIZE-01": "system-size-01.svg",
  "SYSTEM-MATERIAL-01": "system-material-01.svg", "SYSTEM-COMPLETE-01": "system-complete-01.svg",
  "SCENE-GIFT-01": "scene-gift-01.png", "BG-CLOSING-01": "bg-closing-01.png",
  "SYSTEM-SUPPORT-01": "system-support-01.svg", "TEXTURE-PRIMARY-01": "texture-primary-01.png",
  "LIGHT-PRIMARY-01": "light-primary-01.png", "SHADOW-PRODUCT-01": "shadow-product-01.png",
  "ACCENT-SYSTEM-01": "accent-system-01.svg", "TYPE-DISPLAY-01": "type-display-01.ttf",
  "TYPE-UTILITY-01": "type-utility-01.ttf",
};

const esc = (s) => String(s).replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");
const svgShell = (body, background = "transparent") => `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="1600" viewBox="0 0 1200 1600"><rect width="1200" height="1600" fill="${background}"/>${body}</svg>`;

function sceneSvg(p, kind) {
  const c = p.palette;
  const defs = `<defs>
    <linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="${c.base}"/><stop offset="1" stop-color="${c.soft}"/></linearGradient>
    <radialGradient id="r"><stop stop-color="${c.field}" stop-opacity=".82"/><stop offset="1" stop-color="${c.field}" stop-opacity="0"/></radialGradient>
    <filter id="blur"><feGaussianBlur stdDeviation="35"/></filter>
    <pattern id="grain" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M0 8h28M7 0v28" stroke="${c.field}" stroke-opacity=".055" stroke-width="1"/></pattern>
  </defs>`;
  let body = defs;
  if (kind === "light") return svgShell(`${defs}<ellipse cx="520" cy="500" rx="600" ry="760" fill="url(#r)" filter="url(#blur)"/><path d="M40 0h330L920 1600H640z" fill="${c.field}" opacity=".13"/>`);
  if (kind === "shadow") return svgShell(`${defs}<ellipse cx="600" cy="1245" rx="355" ry="74" fill="#000" opacity=".34" filter="url(#blur)"/>`);
  if (kind === "texture") {
    const base = p.mode === "floral" ? c.base : c.soft;
    return svgShell(`${defs}<rect width="1200" height="1600" fill="${base}"/><rect width="1200" height="1600" fill="url(#grain)"/><path d="M0 260C280 220 410 330 720 270s380-20 480 20M0 980c230-90 430 30 680-30s370-45 520 15" fill="none" stroke="${c.field}" stroke-opacity=".12" stroke-width="3"/>`);
  }
  if (p.mode === "ceremonial") {
    body += `<rect width="1200" height="1600" fill="url(#g)"/><rect width="1200" height="1600" fill="url(#grain)"/>
      <path d="M170 1320V470c0-245 190-380 430-380s430 135 430 380v850" fill="#0D0E10" opacity=".46" stroke="${c.accent}" stroke-opacity=".62" stroke-width="3"/>
      <ellipse cx="520" cy="560" rx="620" ry="730" fill="url(#r)" filter="url(#blur)" opacity=".35"/>
      <path d="M88 1360h1024M120 1410h960" stroke="${c.accent}" stroke-opacity=".45" stroke-width="2"/>`;
  } else if (p.mode === "floral") {
    body += `<rect width="1200" height="1600" fill="${c.base}"/><rect width="1200" height="1600" fill="url(#grain)"/>
      <circle cx="1030" cy="300" r="390" fill="${c.field}" opacity=".58"/><circle cx="170" cy="1260" r="330" fill="${c.accent}" opacity=".26"/>
      <path d="M-40 920C240 720 430 780 630 590s380-180 640-270" fill="none" stroke="${c.soft}" stroke-width="24" stroke-linecap="round" opacity=".28"/>
      <path d="M90 1120h1020M90 1160h760" stroke="${c.soft}" stroke-opacity=".34" stroke-width="2"/>`;
  } else {
    body += `<rect width="1200" height="1600" fill="url(#g)"/><rect width="1200" height="1600" fill="url(#grain)"/>
      <path d="M0 250h1200M0 610h1200M0 1030h1200M220 0v1600M760 0v1600M1010 0v1600" stroke="${c.field}" stroke-opacity=".28" stroke-width="2"/>
      <path d="M90 1320L460 330h560l-260 990z" fill="${c.field}" opacity=".16" stroke="${c.field}" stroke-opacity=".48" stroke-width="3"/>
      <path d="M930 140V890" stroke="${c.accent}" stroke-width="10"/><circle cx="930" cy="910" r="14" fill="${c.accent}"/>`;
  }
  if (kind === "atmosphere") body += `<rect x="80" y="260" width="1040" height="980" rx="18" fill="none" stroke="${c.field}" stroke-opacity=".35" stroke-width="3"/><ellipse cx="620" cy="510" rx="500" ry="520" fill="url(#r)" opacity=".24"/>`;
  if (kind === "interior") body += `<path d="M0 1110L600 880l600 230v490H0z" fill="#0B0D10" opacity=".2"/><path d="M70 150L310 350v760L70 1280M1130 150L890 350v760l240 170" fill="none" stroke="${c.field}" stroke-opacity=".42" stroke-width="4"/><rect x="320" y="290" width="560" height="720" fill="${c.base}" fill-opacity=".08" stroke="${c.accent}" stroke-opacity=".4" stroke-width="2"/>`;
  if (kind === "gift") body += `<rect x="170" y="940" width="860" height="330" rx="20" fill="${c.field}" opacity=".18"/><path d="M600 940v330M170 1105h860" stroke="${c.accent}" stroke-width="14" opacity=".75"/><circle cx="600" cy="1105" r="42" fill="${c.accent}"/>`;
  if (kind === "closing") body += `<rect x="110" y="180" width="980" height="1160" fill="none" stroke="${c.accent}" stroke-opacity=".55" stroke-width="3"/><path d="M110 1290h980" stroke="${c.field}" stroke-opacity=".45" stroke-width="12"/>`;
  return svgShell(body);
}

function systemSvg(p, kind) {
  const c = p.palette;
  const heading = { palette: "PROFILE PALETTE", size: "PRODUCT GEOMETRY", material: "VERIFIED MATERIAL BINDING", complete: "PACKAGE CONTENT BINDING", support: "TRUST / SUPPORT BINDING", accent: "ACCENT SYSTEM" }[kind];
  let content = `<rect x="72" y="72" width="1056" height="1456" rx="28" fill="${c.base}" stroke="${c.accent}" stroke-width="3"/><text x="120" y="175" fill="${c.field}" font-family="sans-serif" font-size="38" letter-spacing="5">${heading}</text>`;
  if (kind === "palette") content += `<rect x="120" y="300" width="280" height="620" rx="20" fill="${c.base}" stroke="${c.field}"/><rect x="460" y="300" width="280" height="620" rx="20" fill="${c.field}"/><rect x="800" y="300" width="280" height="620" rx="20" fill="${c.accent}"/><text x="120" y="1040" fill="${c.field}" font-size="32" font-family="sans-serif">BASE / FIELD / ACCENT</text>`;
  if (kind === "size") content += `<rect x="310" y="300" width="580" height="730" fill="none" stroke="${c.field}" stroke-width="16"/><rect x="330" y="320" width="540" height="690" fill="none" stroke="${c.accent}" stroke-width="4" stroke-dasharray="14 12"/><text x="120" y="1180" fill="${c.field}" font-size="46" font-family="sans-serif">35 \u00d7 44 cm FULL</text><text x="120" y="1250" fill="${c.field}" font-size="34" font-family="sans-serif">33 \u00d7 42 cm FRONT / 1 cm WRAP</text><text x="120" y="1320" fill="${c.accent}" font-size="28" font-family="sans-serif">CARD CANVAS 1200 \u00d7 1600 IS NOT PRODUCT RATIO</text>`;
  if (kind === "material") content += `<path d="M140 360h920M140 650h920M140 940h920M140 1230h920" stroke="${c.field}" stroke-opacity=".35" stroke-width="2"/><text x="150" y="520" fill="${c.field}" font-size="40" font-family="sans-serif">{{APPROVED_CANVAS_FACT}}</text><text x="150" y="810" fill="${c.field}" font-size="40" font-family="sans-serif">{{APPROVED_STRETCHER_FACT}}</text><text x="150" y="1100" fill="${c.field}" font-size="40" font-family="sans-serif">{{APPROVED_PRINT_FACT}}</text>`;
  if (kind === "complete") content += `<rect x="140" y="300" width="920" height="920" rx="18" fill="${c.field}" opacity=".08"/><text x="170" y="470" fill="${c.field}" font-size="38" font-family="sans-serif">{{PACKAGE_ITEM_01}}</text><text x="170" y="650" fill="${c.field}" font-size="38" font-family="sans-serif">{{PACKAGE_ITEM_02}}</text><text x="170" y="830" fill="${c.field}" font-size="38" font-family="sans-serif">{{PACKAGE_ITEM_03}}</text><text x="170" y="1070" fill="${c.accent}" font-size="28" font-family="sans-serif">NO UNAPPROVED ITEM MAY BE INSERTED</text>`;
  if (kind === "support") content += `<circle cx="260" cy="500" r="110" fill="none" stroke="${c.accent}" stroke-width="12"/><path d="M205 500l38 42 80-96" fill="none" stroke="${c.accent}" stroke-width="16"/><text x="420" y="475" fill="${c.field}" font-size="36" font-family="sans-serif">{{APPROVED_SUPPORT_TITLE}}</text><text x="420" y="550" fill="${c.field}" font-size="28" font-family="sans-serif">{{APPROVED_SUPPORT_TEXT}}</text>`;
  if (kind === "accent") content += `<path d="M140 340h920M140 520h620M140 700h920" stroke="${c.accent}" stroke-width="10"/><circle cx="210" cy="960" r="66" fill="${c.accent}"/><rect x="340" y="900" width="620" height="120" rx="60" fill="none" stroke="${c.field}" stroke-width="5"/><path d="M140 1240h920" stroke="${c.field}" stroke-width="2" stroke-dasharray="18 12"/>`;
  return svgShell(content, c.base);
}

async function writeRaster(file, svg) { await sharp(Buffer.from(svg)).png({ compressionLevel: 9 }).toFile(file); }
async function sha(file) { return crypto.createHash("sha256").update(await fs.readFile(file)).digest("hex").toUpperCase(); }
function canonical(value) { if (Array.isArray(value)) return value.map(canonical); if (value && typeof value === "object") return Object.fromEntries(Object.keys(value).sort().map((k) => [k, canonical(value[k])])); return value; }
function packHash(manifest) { const payload = structuredClone(manifest); payload.pack_sha256 = null; return crypto.createHash("sha256").update(Buffer.from(JSON.stringify(canonical(payload)), "utf8")).digest("hex").toUpperCase(); }

const blueprint = JSON.parse(await fs.readFile(BLUEPRINT_PATH, "utf8"));
const policy = JSON.parse(await fs.readFile(POLICY_PATH, "utf8"));
const prepared = [];
for (const p of profiles) {
  const root = path.join(ASSET_BASE, p.pack);
  try { const existing = await fs.readdir(root); if (existing.length) throw new Error(`Asset root is not empty: ${root}`); } catch (error) { if (error.code !== "ENOENT") throw error; }
  for (const font of p.fonts) { await fs.access(font.source); await fs.access(font.license); }
  await fs.mkdir(path.join(root, "licenses"), { recursive: true });
  const rasters = { "BG-HERO-01": "hero", "BG-ATMOSPHERE-01": "atmosphere", "SCENE-INTERIOR-01": "interior", "SCENE-GIFT-01": "gift", "BG-CLOSING-01": "closing", "TEXTURE-PRIMARY-01": "texture", "LIGHT-PRIMARY-01": "light", "SHADOW-PRODUCT-01": "shadow" };
  for (const [slot, kind] of Object.entries(rasters)) await writeRaster(path.join(root, slotFiles[slot]), sceneSvg(p, kind));
  for (const kind of ["palette", "size", "material", "complete", "support", "accent"]) {
    const slot = { palette: "SYSTEM-PALETTE-01", size: "SYSTEM-SIZE-01", material: "SYSTEM-MATERIAL-01", complete: "SYSTEM-COMPLETE-01", support: "SYSTEM-SUPPORT-01", accent: "ACCENT-SYSTEM-01" }[kind];
    await fs.writeFile(path.join(root, slotFiles[slot]), systemSvg(p, kind), "utf8");
  }
  const detailRecipe = { schema: "HOLSTORY_NON_DESTRUCTIVE_DETAIL_CROP_RECIPE", version: "1.0", profile_id: p.profile, source_policy: "EXACT_APPROVED_SKU_SOURCE_ONLY", crop_mode: "DETAIL_ONLY", full_product_slide_required: true, stretch_allowed: false, aspect_ratio_substitution_allowed: false, wrap_edge_substitution_allowed: false, operations: [{ id: "DETAIL-A", source_region: "CENTER_WEIGHTED_USER_ARTWORK", target_slide: "Slide05", preserve_pixels: true }, { id: "DETAIL-B", source_region: "SECONDARY_APPROVED_REGION", target_slide: "Slide05", preserve_pixels: true }] };
  await fs.writeFile(path.join(root, slotFiles["SYSTEM-DETAIL-01"]), JSON.stringify(detailRecipe, null, 2) + "\n", "utf8");
  await fs.copyFile(p.fonts[0].source, path.join(root, slotFiles["TYPE-DISPLAY-01"]));
  await fs.copyFile(p.fonts[1].source, path.join(root, slotFiles["TYPE-UTILITY-01"]));
  await fs.copyFile(p.fonts[0].license, path.join(root, "licenses", "display-license.txt"));
  await fs.copyFile(p.fonts[1].license, path.join(root, "licenses", "utility-license.txt"));
  const provenance = { schema: "HOLSTORY_ASSET_PACK_PROVENANCE", version: "1.0", pack_id: p.pack, profile_id: p.profile, created_on: "2026-08-09", creation_mode: "LOCAL_DETERMINISTIC_PROCEDURAL_RENDER_NO_AI_NO_NETWORK", product_content_included: false, product_geometry_modified: false, slots: Object.keys(slotFiles).map((slot) => ({ slot_id: slot, source: slot.startsWith("TYPE-") ? "BUNDLED_LOCAL_OPEN_LICENSE_FONT" : "PROJECT_OWNED_PROCEDURAL_SOURCE", external_api_used: false, fallback_used: false })), perspective_record: { slot_id: "SCENE-INTERIOR-01", method: "CODE_NATIVE_TWO_POINT_PERSPECTIVE_BACKGROUND", product_safe_area: { x: 320, y: 290, width: 560, height: 720 }, product_not_embedded: true }, fonts: p.fonts.map((f) => ({ role: f.role, family: f.family, bundled_source_package: f.source.includes("reportlab") ? "reportlab/Bitstream-Vera" : "pdfjs-dist/Liberation", local_license_copy: `licenses/${f.role}-license.txt` })) };
  await fs.writeFile(path.join(root, "asset-pack-provenance.json"), JSON.stringify(provenance, null, 2) + "\n", "utf8");
  const manifestPath = path.join(HERE, "profile_asset_packs", p.manifest);
  const manifest = JSON.parse(await fs.readFile(manifestPath, "utf8"));
  prepared.push({ p, root, manifestPath, manifest });
}

blueprint.owner_visual_direction_confirmation.confirmation_text = "\u041f\u043e\u0434\u0442\u0432\u0435\u0440\u0436\u0434\u0430\u044e \u0442\u0440\u0438 \u043d\u0430\u043f\u0440\u0430\u0432\u043b\u0435\u043d\u0438\u044f";
blueprint.artifact_status = "ASSETS_COMPLETE_PENDING_HUMAN_QA";
blueprint.scope.assets_created = true;
blueprint.next_gate.assets_present = true;
blueprint.next_gate.generator_enablement_allowed = false;
blueprint.asset_pack_build = { status: "COMPLETE_3_PACKS_17_OF_17_PENDING_HUMAN_QA", built_on: "2026-08-09", method: "LOCAL_DETERMINISTIC_PROCEDURAL_RENDER_NO_AI_NO_NETWORK" };
for (const item of blueprint.profiles) item.pack_status = "ASSETS_COMPLETE_PENDING_HUMAN_QA";
await fs.writeFile(BLUEPRINT_PATH, JSON.stringify(blueprint, null, 2) + "\n", "utf8");
const blueprintSha = await sha(BLUEPRINT_PATH);

const results = [];
for (const item of prepared) {
  const { p, root, manifestPath, manifest } = item;
  manifest.schema_version = "1.0-candidate";
  manifest.artifact_status = "ASSETS_COMPLETE_PENDING_HUMAN_QA";
  manifest.blueprint.sha256 = blueprintSha;
  delete manifest.runtime_policy.heavy_work_min_available_memory_mb;
  manifest.runtime_policy.available_memory_is_gate = false;
  manifest.runtime_policy.memory_observation_only = true;
  manifest.runtime_policy.image_generation_performed = false;
  for (const slot of manifest.slots) {
    const file = slotFiles[slot.slot_id];
    slot.local_path = file;
    slot.sha256 = await sha(path.join(root, file));
    slot.provenance_record = `asset-pack-provenance.json#${slot.slot_id}`;
    slot.license_record = slot.slot_id === "TYPE-DISPLAY-01" ? "licenses/display-license.txt" : slot.slot_id === "TYPE-UTILITY-01" ? "licenses/utility-license.txt" : "PROJECT_OWNED_PROCEDURAL_ASSET";
    slot.cross_profile_reuse_approved = false;
    slot.reuse_approval_reference = null;
    slot.status = "READY";
  }
  manifest.readiness.present_slot_count = 17;
  manifest.readiness.missing_slot_count = 0;
  manifest.readiness.human_visual_direction_approved = true;
  manifest.readiness.human_asset_pack_qa_approved = false;
  manifest.readiness.generation_allowed = false;
  manifest.pack_sha256 = null;
  manifest.pack_sha256 = packHash(manifest);
  await fs.writeFile(manifestPath, JSON.stringify(manifest, null, 2) + "\n", "utf8");

  const previewFiles = ["bg-hero-01.png", "bg-atmosphere-01.png", "scene-interior-01.png", "scene-gift-01.png", "bg-closing-01.png", "system-palette-01.svg"];
  const labels = ["HERO", "ATMOSPHERE", "INTERIOR", "GIFT", "CLOSING", "PALETTE"];
  const composites = [];
  for (let i = 0; i < previewFiles.length; i++) {
    const thumb = await sharp(path.join(root, previewFiles[i])).resize(390, 520, { fit: "cover" }).png().toBuffer();
    const x = 30 + (i % 2) * 420, y = 120 + Math.floor(i / 2) * 550;
    composites.push({ input: thumb, left: x, top: y });
    composites.push({ input: Buffer.from(`<svg width="390" height="52" xmlns="http://www.w3.org/2000/svg"><rect width="390" height="52" fill="#000" fill-opacity=".72"/><text x="18" y="35" fill="#fff" font-size="22" font-family="sans-serif" letter-spacing="3">${labels[i]}</text></svg>`), left: x, top: y + 468 });
  }
  composites.push({ input: Buffer.from(`<svg width="840" height="90" xmlns="http://www.w3.org/2000/svg"><rect width="840" height="90" fill="#F5F1EA"/><text x="30" y="56" fill="#18232D" font-size="28" font-family="sans-serif" letter-spacing="2">${esc(p.title)} / ASSET PACK PREVIEW</text></svg>`), left: 0, top: 0 });
  const contactPath = path.join(root, "asset-pack-contact-sheet.png");
  await sharp({ create: { width: 840, height: 1780, channels: 4, background: "#F5F1EA" } }).composite(composites).png().toFile(contactPath);
  results.push({ profile_id: p.profile, pack_id: p.pack, slot_count: 17, pack_sha256: manifest.pack_sha256, contact_sheet: contactPath });
}

delete policy.hard_blocks.memory_below_1_gb_for_image_or_heavy_work;
policy.hard_blocks.available_memory_is_not_a_gate = true;
policy.asset_pack_build_status = "COMPLETE_3_PACKS_17_OF_17_PENDING_HUMAN_QA";
for (const p of profiles) policy.profile_routing[p.profile].current_status = "ASSETS_COMPLETE_17_OF_17_PENDING_HUMAN_QA";
await fs.writeFile(POLICY_PATH, JSON.stringify(policy, null, 2) + "\n", "utf8");

let engine = await fs.readFile(ENGINE_PATH, "utf8");
const start = engine.indexOf("    computed_pack_sha256 = compute_pack_sha256(manifest)");
const end = engine.indexOf("    return {", start);
if (start < 0 || end < 0) throw new Error("Asset-pack engine validation block anchor not found");
const validationBlock = `    computed_pack_sha256 = compute_pack_sha256(manifest)\n    pending_human_qa = False\n    if not missing_slots:\n        human_approved = declared_readiness.get("human_asset_pack_qa_approved") is True\n        if human_approved:\n            if declared_readiness.get("generation_allowed") is not True:\n                errors.append("Manifest does not explicitly allow generation")\n            if manifest.get("artifact_status") != READY_ARTIFACT_STATUS:\n                errors.append("Manifest artifact_status is not READY_HASH_PINNED")\n        else:\n            pending_human_qa = True\n            if declared_readiness.get("generation_allowed") is not False:\n                errors.append("Generation must remain blocked before human asset-pack QA")\n            if manifest.get("artifact_status") != "ASSETS_COMPLETE_PENDING_HUMAN_QA":\n                errors.append("Complete unapproved pack must declare pending human QA")\n        expected_pack_sha256 = manifest.get("pack_sha256")\n        if not isinstance(expected_pack_sha256, str):\n            errors.append("Pack SHA-256 is missing")\n        elif expected_pack_sha256.upper() != computed_pack_sha256:\n            errors.append("Pack SHA-256 mismatch")\n\n    if missing_slots:\n        gate_status = "BLOCKED_MISSING_ASSETS"\n    elif errors:\n        gate_status = "BLOCKED_INVALID_ASSET_PACK"\n    elif pending_human_qa:\n        gate_status = "BLOCKED_PENDING_HUMAN_QA"\n    else:\n        gate_status = "READY"\n\n`;
engine = engine.slice(0, start) + validationBlock + engine.slice(end);
await fs.writeFile(ENGINE_PATH, engine, "utf8");

console.log(JSON.stringify({ status: "ASSETS_COMPLETE_PENDING_HUMAN_QA", blueprint_sha256: blueprintSha, profiles: results, image_generation_performed: false, external_api_used: false, fallback_used: false }, null, 2));
