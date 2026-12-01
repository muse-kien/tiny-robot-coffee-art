// Moka — Tiny Robot Coffee Buddy, a make.fun program entry.
//
// The artwork is rendered at build time by tools/render.py and committed
// here as image.png (a 1024x1024 PNG under 1 MiB). This program is the
// entrypoint the grader runs: it carries that committed image, unchanged,
// into the output directory as entry.png.
//
// The grader runs with no network on a read-only copy of the repository,
// so the image has to live in the tree already — and it does. The copy is
// byte-for-byte, so running the program twice always writes identical
// bytes, and the program refuses to write anything that is not a valid
// square PNG inside the competition's size cap.
import { copyFileSync, existsSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const PNG_SIGNATURE = Buffer.from([
  0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a,
]);
const EXPECTED_SIDE = 1024;
const MAX_BYTES = 1024 * 1024;

function abort(message: string): never {
  console.error(`tiny-robot-coffee: ${message}`);
  process.exit(1);
}

function pngSide(buffer: Buffer): { width: number; height: number } {
  // IHDR chunk: 8-byte signature, 4-byte length, 4-byte "IHDR",
  // then width and height as big-endian uint32.
  if (buffer.length < 29 || buffer.subarray(12, 16).toString("ascii") !== "IHDR") {
    abort("image.png has no IHDR chunk where a PNG should");
  }
  return {
    width: buffer.readUInt32BE(16),
    height: buffer.readUInt32BE(20),
  };
}

const here = dirname(fileURLToPath(import.meta.url));
const sourcePath = join(here, "image.png");
const outputDir = process.env.MAKEFUN_OUTPUT_DIR ?? join(here, "output");
const targetPath = join(outputDir, "entry.png");

if (!existsSync(sourcePath)) {
  abort("image.png is missing next to main.ts — run tools/render.py first");
}

const bytes = statSync(sourcePath).size;
if (bytes > MAX_BYTES) {
  abort(`image.png is ${bytes} bytes, over the 1 MiB gate`);
}

const header = readFileSync(sourcePath).subarray(0, PNG_SIGNATURE.length);
if (!header.equals(PNG_SIGNATURE)) {
  abort("image.png does not start with the PNG signature");
}

const { width, height } = pngSide(readFileSync(sourcePath));
if (width !== EXPECTED_SIDE || height !== EXPECTED_SIDE) {
  abort(`image.png is ${width}x${height}, expected ${EXPECTED_SIDE}x${EXPECTED_SIDE}`);
}

mkdirSync(outputDir, { recursive: true });
copyFileSync(sourcePath, targetPath);
console.log(
  `tiny-robot-coffee: wrote ${targetPath} (${width}x${height}, ${bytes} bytes)`,
);
