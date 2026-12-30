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

/** Parse a file as opened. `bytes` are the bytes the fields cover (a packed .blend is unpacked first). Throws only when the file is over 16 MiB. */
export function open(input: Uint8Array): { model: Model; bytes: Uint8Array; faults: ReturnType<typeof diagnose> } {
  if (input.length > MAX) throw new Error("This lab opens files of up to 16 MiB.");
  const file = unwrap(input, "en");
  const model = fields(FORMATS, file.b, "en");
  findFiles(model, FORMATS, file.b, "en");
  tell(model, file);
  return { model, bytes: file.b, faults: diagnose(model, file.b, translator("en")) };
}

(globalThis as any).__anatomy = {
  open,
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
