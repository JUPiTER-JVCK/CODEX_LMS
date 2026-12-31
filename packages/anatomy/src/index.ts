// What the pack hands to the page: open a file, and the parts of File Anatomy's own views that the sheet reuses.
// No DOM work here. The sheet itself is src/ws-anatomy.js in the book.
import { diagnose } from "../vendor/src/core/diagnose";
import { translator } from "../vendor/src/core/i18n";
import type { Model } from "../vendor/src/core/model";
import { colourAt, pixelAt, pixelBytes, rgbaOf } from "../vendor/src/core/raster";
import { strings, STR_MIN } from "../vendor/src/core/strings";
import { byteMap, Cls, d2xy, entropySeries, graphWindow, xy2d } from "../vendor/src/core/viz";
import { fields, findFiles, tell, unwrap } from "../vendor/src/formats/parse";
import { bitfield, hasBits } from "../vendor/src/view/bits";
import { mapSvg } from "../vendor/src/view/map";
import { fieldAt, findFields, readings } from "../vendor/src/view/render";
import { blocksHtml, byteMapLegend, CLASS_RGB, ENT, entropySvg, rampRgb } from "../vendor/src/view/viz";
import { FORMATS } from "virtual:formats";

const MAX = 16 * 1024 * 1024;

/** Fix singular "N byte" counts (N != 1) while preserving "1 byte", "16-byte header", and "a 0 byte". */
export function fixBytePlurals(text: string): string {
  if (!text || !text.includes(" byte")) return text;
  return text.replace(/(?<!\ba\s)\b(?!1\b)(\d+(?:,\d+)*)\s+byte\b/g, "$1 bytes");
}

/** Expected hex digit width of a checksum value from its kind and field byte size. */
export function checksumWidth(name: string, desc: string, n: number): number {
  const src = `${name} ${desc}`;
  if (/\bcrc[- ]?8\b/i.test(src)) return 2;
  if (/\bcrc[- ]?16\b/i.test(src)) return 4;
  if (/\bcrc[- ]?24\b/i.test(src)) return 6;
  if (/\b(?:crc[- ]?32|adler[- ]?32)\b/i.test(src)) return 8;
  if (/\bcrc[- ]?64\b/i.test(src)) return 16;
  if (n === 1 || n === 2 || n === 3 || n === 4 || n === 8) return n * 2;
  if (/\b64[- ]bit\b/i.test(src)) return 16;
  if (/\b32[- ]bit\b/i.test(src)) return 8;
  if (/\b24[- ]bit\b/i.test(src)) return 6;
  if (/\b16[- ]bit\b/i.test(src)) return 4;
  if (/\b8[- ]bit\b/i.test(src)) return 2;
  return 8;
}

function normalizeModel(model: Model) {
  for (const f of model.fields) {
    if (f.name) f.name = fixBytePlurals(f.name);
    if (f.val) f.val = fixBytePlurals(f.val);
    if (f.desc) f.desc = fixBytePlurals(f.desc);
    if (f.k === "chk" && f.val && f.val.includes("0x")) {
      const width = checksumWidth(f.name || "", f.desc || "", f.n);
      f.val = f.val.replace(/\b0x([0-9a-fA-F]+)\b/g, (_, hex) => "0x" + hex.toUpperCase().padStart(width, "0"));
    }
  }
  for (const g of model.groups) {
    if (g.name) g.name = fixBytePlurals(g.name);
  }
  if (model.tour) {
    for (const step of model.tour) {
      if (step.say) step.say = fixBytePlurals(step.say);
    }
  }
}

/** Parse a file as opened. `bytes` are the bytes the fields cover (a packed .blend is unpacked first). Throws only when the file is over 16 MiB. */
export function open(input: Uint8Array): { model: Model; bytes: Uint8Array; faults: ReturnType<typeof diagnose> } {
  if (input.length > MAX) throw new Error("This lab opens files of up to 16 MiB.");
  const file = unwrap(input, "en");
  const model = fields(FORMATS, file.b, "en");
  findFiles(model, FORMATS, file.b, "en");
  tell(model, file);
  normalizeModel(model);
  const faults = diagnose(model, file.b, translator("en"));
  faults.summary = fixBytePlurals(faults.summary);
  for (const f of faults.findings) {
    f.title = fixBytePlurals(f.title);
    f.detail = fixBytePlurals(f.detail);
  }
  return { model, bytes: file.b, faults };
}

(globalThis as any).__anatomy = {
  open,
  checksumWidth,
  fixBytePlurals,
  /** The index of the field that holds byte `o`. */
  fieldAt,
  /** Indexes of the fields whose name, value or description holds the text. */
  findFields,
  /** The structure map as an SVG string: mapSvg(model, name, size, "en", "h" | "v"). */
  mapSvg,
  /** The bits of a flags field as an HTML string, for fields where hasBits() is true: bitfield(field, bytes, originalBytes, "en"). */
  bitfield, hasBits,
  /** [name, value] pairs: the selected bytes read as numbers, times and text. */
  readings,
  byteMap, Cls, d2xy, xy2d, CLASS_RGB, rampRgb, byteMapLegend,
  entropySeries, graphWindow, entropySvg, ENT, blocksHtml,
  strings, STR_MIN, colourAt, pixelAt, pixelBytes, rgbaOf,
};
