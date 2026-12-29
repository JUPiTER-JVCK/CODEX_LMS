// Runs the vendored parsers on every sample. Not part of `npm test` until Phase 0 of docs/anatomy/PLAN.md has run it once.
// usage: npm run test:parsers -w @codex/anatomy
import assert from "node:assert/strict";
import { execFileSync } from "node:child_process";
import fs from "node:fs";
import os from "node:os";
import path from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { gunzipSync } from "node:zlib";

const root = path.join(path.dirname(fileURLToPath(import.meta.url)), "..");
const out = fs.mkdtempSync(path.join(os.tmpdir(), "anatomy-"));
execFileSync(process.execPath, ["build.mjs"], { cwd: root, env: { ...process.env, ANATOMY_ALL: "1", ANATOMY_OUT: out } });
const unzip = (f) => gunzipSync(fs.readFileSync(path.join(out, f))).toString("utf8");
const data = JSON.parse(unzip("anatomy-data.json.gz")).formats;
new Function(unzip("anatomy.js.gz"))();
const { open } = globalThis.__anatomy;

for (const [id, f] of Object.entries(data)) test(id, () => {
  for (const s of f.samples) {
    const { model: m, bytes } = open(new Uint8Array(Buffer.from(s.b64, "base64")));
    const where = id + "/" + s.id;
    assert.equal(m.fmt, f.name, where + " is recognised");
    let end = 0;
    for (const x of m.fields) { assert.equal(x.o, end, where + " has no hole"); assert.ok(x.n > 0); end = x.o + x.n; }
    assert.equal(end, bytes.length, where + " is covered to the end");
    assert.doesNotMatch(JSON.stringify([m.groups, m.tour]), /undefined|NaN|\[object/, where + " has no broken sentence");
  }
});
