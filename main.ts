// Funniest Screenshot entry — stdlib-only copier (Node 22, no dependencies).
//
// The finished screenshot ships in this repo as entry.png. This program just
// copies it into MAKEFUN_OUTPUT_DIR and verifies the copy, so the graded run
// never needs any third-party package (the earlier Pillow-based main.py was
// rejected because Pillow is not installed in the grader's python image).
import { chmodSync, copyFileSync, mkdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1_048_576;
const MAX_DIM = 1024;
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "out";
const target = join(outDir, "entry.png");

mkdirSync(outDir, { recursive: true });
copyFileSync(source, target);
chmodSync(target, 0o644);

const shipped = readFileSync(source);
const copied = readFileSync(target);
if (!shipped.equals(copied)) {
  throw new Error("entry.png copy is not byte-identical to the shipped file");
}
if (copied.length > MAX_BYTES) {
  throw new Error(`entry.png is ${copied.length} bytes, over the ${MAX_BYTES} byte limit`);
}
if (copied.length < 33 || !copied.subarray(0, 8).equals(PNG_MAGIC)) {
  throw new Error("entry.png does not start with the PNG magic bytes");
}
if (copied.toString("ascii", 12, 16) !== "IHDR") {
  throw new Error("entry.png first chunk is not IHDR, cannot read dimensions");
}
const width = copied.readUInt32BE(16);
const height = copied.readUInt32BE(20);
if (width > MAX_DIM || height > MAX_DIM) {
  throw new Error(`entry.png is ${width}x${height}, over the ${MAX_DIM}x${MAX_DIM} limit`);
}
const mode = statSync(target).mode & 0o777;
if (mode !== 0o644) {
  throw new Error(`entry.png mode is ${mode.toString(8)}, expected 644`);
}
console.log(`Wrote ${target} (${copied.length} bytes, ${width}x${height}, mode 0644)`);
