import crypto from "node:crypto";
import fs from "node:fs/promises";
import os from "node:os";
import path from "node:path";
import process from "node:process";
import { createRequire } from "node:module";
import { fileURLToPath } from "node:url";

const require = createRequire(import.meta.url);
const sharp = require("sharp");
const ROOT = path.dirname(fileURLToPath(import.meta.url));

function parseArgs(argv) {
  const result = {};
  for (let index = 0; index < argv.length; index += 1) {
    const token = argv[index];
    if (!token.startsWith("--")) continue;
    const key = token.slice(2);
    result[key] = argv[index + 1];
    index += 1;
  }
  return result;
}

async function readJson(filePath) {
  return JSON.parse(await fs.readFile(filePath, "utf8"));
}

async function sha256(filePath) {
  const payload = await fs.readFile(filePath);
  return crypto.createHash("sha256").update(payload).digest("hex").toUpperCase();
}

async function writeJsonAtomic(filePath, payload) {
  await fs.mkdir(path.dirname(filePath), { recursive: true });
  const temporary = `${filePath}.tmp`;
  await fs.writeFile(temporary, `${JSON.stringify(payload, null, 2)}\n`, "utf8");
  await fs.rename(temporary, filePath);
}

async function renderTemplate(basePath, overlays, outputPath) {
  await fs.mkdir(path.dirname(outputPath), { recursive: true });
  const composite = overlays.map((item) => ({
    input: item.path,
    blend: item.blend,
  }));
  await sharp(basePath, { density: 144 })
    .resize(1200, 1600, { fit: "fill" })
    .ensureAlpha()
    .composite(composite)
    .flatten({ background: "#F4F1EB" })
    .png({ compressionLevel: 9 })
    .toFile(outputPath);
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  const workspace = process.env.HOLSTORY_WORKSPACE
    || path.join(os.homedir(), "OneDrive", "Документы", "HMOS_RAW HMOS SORTED");
  const contractPath = path.resolve(
    args.contract || path.join(ROOT, "profile_aware_herogenerator_staging_contract_v1.0.json"),
  );
  const outputRoot = path.resolve(
    args["output-dir"]
      || path.join(workspace, "HOLSTORY_LOCAL_GENERATION_STAGING", "profile-aware-v1", "profile_templates"),
  );
  const contract = await readJson(contractPath);
  const routes = {
    "01": { base: "bg-hero-01.png", overlays: [["light-primary-01.png", "screen"], ["shadow-product-01.png", "multiply"]] },
    "02": { base: "bg-atmosphere-01.png", overlays: [["light-primary-01.png", "screen"], ["shadow-product-01.png", "multiply"]] },
    "03": { base: "scene-interior-01.png", overlays: [["light-primary-01.png", "screen"]] },
    "04": { base: "system-palette-01.svg", overlays: [] },
    "05": { base: "texture-primary-01.png", overlays: [["accent-system-01.svg", "over"]] },
    "06": { base: "system-size-01.svg", overlays: [] },
    "07": { base: "system-material-01.svg", overlays: [] },
    "08": { base: "system-complete-01.svg", overlays: [] },
    "09": { base: "scene-gift-01.png", overlays: [["light-primary-01.png", "screen"], ["shadow-product-01.png", "multiply"]] },
    "10": { base: "bg-closing-01.png", overlays: [["light-primary-01.png", "screen"], ["shadow-product-01.png", "multiply"]] },
    "11": { base: "system-support-01.svg", overlays: [] },
  };

  const profiles = {};
  for (const [profileId, pack] of Object.entries(contract.asset_packs)) {
    if (pack.human_visual_qa !== true) {
      throw new Error(`Asset pack ${pack.pack_id} has not passed human visual QA`);
    }
    const packRoot = path.resolve(ROOT, pack.relative_root);
    const profileRoot = path.join(outputRoot, profileId);
    const templates = {};
    for (const [slideId, route] of Object.entries(routes)) {
      const basePath = path.join(packRoot, route.base);
      const overlays = route.overlays.map(([filename, blend]) => ({
        path: path.join(packRoot, filename),
        blend,
      }));
      const outputPath = path.join(profileRoot, `${slideId}.png`);
      await renderTemplate(basePath, overlays, outputPath);
      templates[slideId] = {
        path: outputPath,
        sha256: await sha256(outputPath),
        source_files: [route.base, ...route.overlays.map(([filename]) => filename)],
      };
    }
    const fontsRoot = path.join(profileRoot, "fonts");
    await fs.mkdir(fontsRoot, { recursive: true });
    const fonts = {};
    for (const filename of ["type-display-01.ttf", "type-utility-01.ttf"]) {
      const sourcePath = path.join(packRoot, filename);
      const targetPath = path.join(fontsRoot, filename);
      await fs.copyFile(sourcePath, targetPath);
      fonts[filename] = { path: targetPath, sha256: await sha256(targetPath) };
    }
    profiles[profileId] = {
      pack_id: pack.pack_id,
      pack_sha256: pack.pack_sha256,
      human_visual_qa: true,
      templates,
      fonts,
    };
  }

  const manifest = {
    schema_version: "1.0",
    artifact_type: "HOLSTORY_PROFILE_TEMPLATE_MATERIALIZATION_MANIFEST",
    artifact_status: "COMPLETE_3_PROFILES_11_TEMPLATES_EACH",
    contract_path: contractPath,
    output_root: outputRoot,
    profile_count: Object.keys(profiles).length,
    template_count: Object.values(profiles).reduce(
      (total, profile) => total + Object.keys(profile.templates).length,
      0,
    ),
    image_generation_performed: false,
    deterministic_asset_composition_performed: true,
    profiles,
  };
  const manifestPath = path.join(outputRoot, "template_manifest.json");
  await writeJsonAtomic(manifestPath, manifest);
  process.stdout.write(`${JSON.stringify({
    profile_count: manifest.profile_count,
    template_count: manifest.template_count,
    output_root: outputRoot,
  })}\n`);
}

await main();
