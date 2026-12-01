// Moka — Morning Brew Buddy.
//
// Moka (Model MOKA-07) is a tiny cream robot holding an oversized
// terracotta mug of coffee. The artwork is drawn offline by
// tools/render.py and committed here as image.png. This program
// validates the image (PNG signature, 1024x1024, IEND trailer, under
// 1 MiB) and copies it, unchanged, to entry.png in the output
// directory.
import { copyFileSync, existsSync, mkdirSync, readFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import process from "node:process";

const PNG_SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);
const IEND_TRAILER = Buffer.from([
  0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae, 0x42, 0x60, 0x82,
]);
const EXPECTED_SIDE = 1024;
const MAX_BYTES = 1024 * 1024;

function abort(message: string): never {
  console.error(`tiny-robot-coffee: ${message}`);
  process.exit(1);
}

function isPermissionError(err: unknown): boolean {
  return (
    typeof err === "object" &&
    err !== null &&
    "code" in err &&
    (err.code === "EACCES" || err.code === "EPERM" || err.code === "EROFS")
  );
}

// A directory env var counts only when it is set to a non-blank value;
// an empty or whitespace-only value is treated as unset.
function envDir(name: string): string | null {
  const value = process.env[name];
  if (value === undefined) return null;
  const trimmed = value.trim();
  return trimmed.length > 0 ? trimmed : null;
}

function resolveOutputDir(): string {
  const fromEnv = envDir("MAKEFUN_OUTPUT_DIR") ?? envDir("OUTPUT_DIR");
  if (fromEnv !== null) return fromEnv;
  // The scorer reads /output/entry.png, so that is the default.
  try {
    mkdirSync("/output", { recursive: true });
    return "/output";
  } catch (err) {
    if (!isPermissionError(err)) throw err;
  }
  // /output is not writable here: use an output folder under the
  // working directory instead (never inside the repository tree).
  const cwdDir = join(process.cwd(), "output");
  mkdirSync(cwdDir, { recursive: true });
  return cwdDir;
}

// Validate the whole file from a single read: size cap, PNG signature,
// IHDR dimensions, and the IEND trailer (a missing trailer means the
// file is truncated).
function validatePng(buffer: Buffer): { width: number; height: number } {
  if (buffer.length > MAX_BYTES) {
    abort(`image.png is ${buffer.length} bytes, over the 1 MiB cap`);
  }
  if (buffer.length < 33 || !buffer.subarray(0, 8).equals(PNG_SIGNATURE)) {
    abort("image.png does not start with the PNG signature");
  }
  if (buffer.subarray(12, 16).toString("ascii") !== "IHDR") {
    abort("image.png has no IHDR chunk where a PNG should");
  }
  const width = buffer.readUInt32BE(16);
  const height = buffer.readUInt32BE(20);
  if (width !== EXPECTED_SIDE || height !== EXPECTED_SIDE) {
    abort(`image.png is ${width}x${height}, expected ${EXPECTED_SIDE}x${EXPECTED_SIDE}`);
  }
  if (!buffer.subarray(buffer.length - IEND_TRAILER.length).equals(IEND_TRAILER)) {
    abort("image.png has no IEND trailer — the file may be truncated");
  }
  return { width, height };
}

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, "image.png");
const outputDir = resolveOutputDir();
const targetPath = join(outputDir, "entry.png");

if (!existsSync(sourcePath)) {
  abort("image.png is missing next to main.ts — run tools/render.py first");
}

const buffer = readFileSync(sourcePath);
const { width, height } = validatePng(buffer);
mkdirSync(outputDir, { recursive: true });
copyFileSync(sourcePath, targetPath);
console.log(
  `tiny-robot-coffee: wrote ${targetPath} (${width}x${height}, ${buffer.length} bytes)`,
);
