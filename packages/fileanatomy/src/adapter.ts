import { builder } from '../vendor/src/core/model';
import type { Builder, Field, Kind } from '../vendor/src/core/model';
import { translator } from '../vendor/src/core/i18n';
import { flac } from '../vendor/src/formats/flac';
import { ogg } from '../vendor/src/formats/ogg';
import { aac } from '../vendor/src/formats/aac';
import { mkv } from '../vendor/src/formats/mkv';
import { xz } from '../vendor/src/formats/xz';
import { sevenZip } from '../vendor/src/formats/sevenzip';
import { javaClass } from '../vendor/src/formats/javaClass';
import { tiff } from '../vendor/src/formats/tiff';
import { aiff } from '../vendor/src/formats/aiff';
import { caf } from '../vendor/src/formats/caf';
import { wav } from '../vendor/src/formats/wav';
import { iso } from '../vendor/src/formats/iso';
import { dicom } from '../vendor/src/formats/dicom';

const GROUP_MAP: Record<Kind, string> = {
  sig: 'mg',
  len: 'ln',
  dat: 'da',
  chk: 'ck',
  gap: 'pd',
  hdr: 'me',
  str: 'me',
};

export interface BookField {
  o: number;
  n: number;
  name: string;
  val: string;
  g: string;
  note: string;
}

export interface BookParseResult {
  kind: string;
  fields: BookField[];
  hexFrom?: number;
  foldNote?: string;
  data?: Uint8Array;
  render?: (el: HTMLElement) => void;
}

function esc(s: string): string {
  return String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c] || c));
}

function cleanText(s: string): string {
  return String(s || '')
    .replace(/\bcolor\b/g, 'colour')
    .replace(/\bcolors\b/g, 'colours')
    .replace(/\bColor\b/g, 'Colour')
    .replace(/\bserialization\b/g, 'serialisation')
    .replace(/ · —/g, '')
    .replace(/—/g, ', ')
    .replace(/–/g, '-')
    .replace(/’/g, "'");
}

function padChecksums(val: string, fieldBytes: number, fieldName: string): string {
  const m = /CRC-(8|16|32|64)\b/i.exec(fieldName);
  const width = m ? Number(m[1]) / 4 : fieldBytes > 0 && fieldBytes <= 8 ? fieldBytes * 2 : 0;
  if (!width) return val;
  return val.replace(/0x([0-9A-Fa-f]+)/g, (_, hex: string) => {
    if (hex.length >= width) return `0x${hex.toUpperCase()}`;
    return `0x${hex.toUpperCase().padStart(width, '0')}`;
  });
}

function mapField(f: Field): BookField {
  const g = GROUP_MAP[f.k] || 'me';
  const name = cleanText(f.name);
  let note = cleanText(f.desc || '');
  if (f.bad) {
    const extra = f.k === 'chk'
      ? 'The stored checksum does not match.'
      : f.bad === 'eof'
        ? 'This value points past the end of the file.'
        : 'This value does not match the format rules.';
    note = note ? `${note} (${extra})` : extra;
  }
  const rawVal = cleanText(f.val);
  const val = g === 'ck' ? padChecksums(rawVal, f.n, name) : rawVal;
  return {
    o: f.o,
    n: f.n,
    name,
    val,
    g,
    note,
  };
}

function adapt(fn: (b: Uint8Array, B: Builder) => void, baseKind: string, opts?: { isoSlice?: boolean }) {
  const t = translator('en');
  return function parse(u: Uint8Array): BookParseResult {
    const raw = u instanceof Uint8Array ? u : new Uint8Array(0);
    if (raw.length === 0) {
      return {
        kind: `${baseKind} (invalid)`,
        fields: [],
        render: (el: HTMLElement) => {
          el.innerHTML = `<p class="fm-bad">${esc('File is empty (0 bytes).')}</p>`;
        },
      };
    }
    let data = raw;
    let hexFrom = 0;
    let foldNote = '';
    if (opts?.isoSlice && raw.length > 0 && raw.length < 32768) {
      // Restore the 32,768-byte zero system area in memory so iso.ts emits real offsets.
      data = new Uint8Array(32768 + raw.length);
      data.set(raw, 32768);
      hexFrom = 32768;
      foldNote = '0x0000 to 0x7FFF: 32,768 zero bytes, not drawn';
    }
    try {
      const B = builder(t);
      fn(data, B);
      const model = B.done(data);
      const fields = model.fields
        .filter((f) => f.n > 0 && f.o >= 0 && f.o + f.n <= data.length)
        .map(mapField);
      const truncated = model.short !== undefined;
      const bad = model.fields.some((f) => f.bad);
      const suffix = truncated ? ' (truncated)' : bad ? ' (checksum mismatch)' : '';
      const shortAt = truncated ? Math.min(model.short as number, data.length) : 0;
      const errMsg = truncated
        ? `File appears truncated at offset ${shortAt} of ${data.length} bytes.`
        : model.partial
          ? cleanText(model.partial)
          : '';
      const res: BookParseResult = {
        kind: `${baseKind}${suffix}`,
        fields,
        render: errMsg
          ? (el: HTMLElement) => {
              el.innerHTML = `<p class="fm-bad">${esc(errMsg)}</p>`;
            }
          : undefined,
      };
      if (hexFrom > 0) {
        res.hexFrom = hexFrom;
        res.foldNote = foldNote;
        res.data = data;
      }
      return res;
    } catch (e) {
      const msg = e instanceof Error ? e.message : String(e);
      return {
        kind: `${baseKind} (invalid)`,
        fields: [],
        render: (el: HTMLElement) => {
          el.innerHTML = `<p class="fm-bad">${esc(`Parser stopped safely: ${msg}`)}</p>`;
        },
      };
    }
  };
}

const parsers = {
  flac: adapt(flac, 'FLAC audio (.flac)'),
  ogg: adapt(ogg, 'Ogg stream (.ogg)'),
  aac: adapt(aac, 'AAC ADTS audio (.aac)'),
  mkv: adapt(mkv, 'Matroska / WebM (.mkv)'),
  xz: adapt(xz, 'XZ compressed stream (.xz)'),
  sevenzip: adapt(sevenZip, '7-Zip archive (.7z)'),
  class: adapt(javaClass, 'Java class file (.class)'),
  tiff: adapt(tiff, 'TIFF image (.tiff)'),
  aiff: adapt(aiff, 'AIFF audio (.aiff)'),
  caf: adapt(caf, 'Core Audio Format (.caf)'),
  rf64: adapt(wav, 'RF64 audio (.rf64)'),
  iso: adapt(iso, 'ISO 9660 disc image (.iso, slice from 0x8000)', { isoSlice: true }),
  dicom: adapt(dicom, 'DICOM medical image (.dcm)'),
};

(globalThis as Record<string, unknown>).__fmtAnatomy = parsers;
export default parsers;
