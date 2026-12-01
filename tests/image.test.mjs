// Gate checks for the Tiny Robot Coffee Buddy entry.
// Verifies the artwork PNG (square, 1024x1024, <= 1 MiB), that main.ts
// reproduces it byte-for-byte and deterministically, and that the
// screenshots/ set matches the artwork.
import { test } from "node:test";
import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { createHash } from "node:crypto";
import { existsSync, readFileSync, rmSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const root = dirname(here);
const artPath = join(root, "image.png");

function sha256(path) {
  return createHash("sha256").update(readFileSync(path)).digest("hex");
}

function pngSize(buffer) {
  assert.equal(buffer.subarray(0, 8).toString("hex"), "89504e470d0a1a0a");
  assert.equal(buffer.subarray(12, 16).toString("ascii"), "IHDR");
  return { width: buffer.readUInt32BE(16), height: buffer.readUInt32BE(20) };
}

function runMain(outDir) {
  const r = spawnSync("node", ["main.ts"], {
    cwd: root,
    env: { ...process.env, MAKEFUN_OUTPUT_DIR: outDir },
    encoding: "utf8",
  });
  assert.equal(r.status, 0, r.stderr || r.stdout);
  return join(outDir, "entry.png");
}

test("artwork is a square 1024x1024 PNG under 1 MiB", () => {
  assert.ok(existsSync(artPath), "image.png must exist");
  const bytes = statSync(artPath).size;
  assert.ok(bytes <= 1024 * 1024, `image.png is ${bytes} bytes, over 1 MiB`);
  assert.ok(bytes > 50_000, `image.png is only ${bytes} bytes, suspiciously small`);
  const { width, height } = pngSize(readFileSync(artPath));
  assert.equal(width, 1024);
  assert.equal(height, 1024);
});

test("main.ts reproduces the artwork byte-for-byte, twice", () => {
  const first = runMain(join(root, "output-test-a"));
  const second = runMain(join(root, "output-test-b"));
  try {
    assert.equal(sha256(first), sha256(artPath));
    assert.equal(sha256(second), sha256(first));
    const { width, height } = pngSize(readFileSync(first));
    assert.equal(width, 1024);
    assert.equal(height, 1024);
  } finally {
    rmSync(join(root, "output-test-a"), { recursive: true, force: true });
    rmSync(join(root, "output-test-b"), { recursive: true, force: true });
  }
});

test("screenshots match the artwork at their sizes", () => {
  for (const [name, side] of [
    ["01-cover.png", 1024],
    ["02-icon-128.png", 128],
    ["03-icon-64.png", 64],
  ]) {
    const p = join(root, "screenshots", name);
    assert.ok(existsSync(p), `${name} must exist`);
    const { width, height } = pngSize(readFileSync(p));
    assert.equal(width, side, name);
    assert.equal(height, side, name);
  }
});
