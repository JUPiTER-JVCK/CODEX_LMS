// Runs the bundled parsers on every sample.
// usage: npm run test:parsers -w @codex/anatomy
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { after, test } from "node:test";
import { fileURLToPath } from "node:url";
import { gunzipSync } from "node:zlib";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = fs.mkdtempSync(path.join(os.tmpdir(), "anatomy-"));
after(() => fs.rmSync(out, { recursive: true, force: true }));
execFileSync(process.execPath, ["build.mjs"], { cwd: root, env: { ...process.env, ANATOMY_ALL: "1", ANATOMY_OUT: out } });
const unzip = (f) => gunzipSync(fs.readFileSync(path.join(out, f))).toString("utf8");
const data = JSON.parse(unzip("sheets-data.json.gz")).formats;
new Function(unzip("sheets.js.gz"))();
const { open } = globalThis.__anatomy;
const brokenText = /\b(?:undefined|NaN)\b|\[object\b/;

for (const [id, f] of Object.entries(data)) test(id, () => {
  for (const s of f.samples) {
    const { model: m, bytes } = open(new Uint8Array(Buffer.from(s.b64, "base64")));
    const where = id + "/" + s.id;
    assert.equal(m.fmt, f.name, where + " is recognised");
    let end = 0;
    for (const x of m.fields) { assert.equal(x.o, end, where + " has no hole"); assert.ok(x.n > 0); end = x.o + x.n; }
    assert.equal(end, bytes.length, where + " is covered to the end");
    for (const group of m.groups) {
      assert.doesNotMatch(group.name, brokenText, where + " group name");
    }
    for (const { say } of m.tour ?? []) {
      let prose = say;
      // LC_DYSYMTAB counts undefined symbols; DICOM uses FFFFFFFF for an undefined length.
      if (id === "macho" && prose.includes("LC_DYSYMTAB")) {
        prose = prose.replace(/\band \d+ undefined\.$/, "");
      }
      if (id === "dicom") {
        prose = prose.replace("has undefined length (FFFFFFFF)", "");
      }
      assert.doesNotMatch(prose, brokenText, where + " tour step");
    }
  }
});
