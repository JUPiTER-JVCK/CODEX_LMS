import { builder } from '../vendor/src/core/model';
import type { Builder, Field, Kind } from '../vendor/src/core/model';
import { translator } from '../vendor/src/core/i18n';
import { flac } from '../vendor/src/formats/flac';
import { mkv } from '../vendor/src/formats/mkv';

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
  render?: (el: HTMLElement) => void;
}

function esc(s: string): string {
  return String(s).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c] || c));
}

function mapField(f: Field): BookField {
  let note = f.desc || '';
  if (f.bad) {
    const extra = f.k === 'chk'
      ? 'The stored checksum does not match.'
      : f.bad === 'eof'
        ? 'This value points past the end of the file.'
        : 'This value does not match the format rules.';
    note = note ? `${note} (${extra})` : extra;
  }
  return {
    o: f.o,
    n: f.n,
    name: f.name,
    val: f.val,
    g: GROUP_MAP[f.k] || 'me',
    note,
  };
}

function adapt(fn: (b: Uint8Array, B: Builder) => void, baseKind: string) {
  const t = translator('en');
  return function parse(u: Uint8Array): BookParseResult {
    const data = u instanceof Uint8Array ? u : new Uint8Array(0);
    if (data.length === 0) {
      return {
        kind: `${baseKind} (invalid)`,
        fields: [],
        render: (el: HTMLElement) => {
          el.innerHTML = `<p class="fm-bad">${esc('File is empty (0 bytes).')}</p>`;
        },
      };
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
      const errMsg = truncated
        ? `File appears truncated at offset ${model.short} of ${data.length} bytes.`
        : model.partial
          ? model.partial
          : '';
      return {
        kind: `${baseKind}${suffix}`,
        fields,
        render: errMsg
          ? (el: HTMLElement) => {
              el.innerHTML = `<p class="fm-bad">${esc(errMsg)}</p>`;
            }
          : undefined,
      };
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
  mkv: adapt(mkv, 'Matroska / WebM (.mkv)'),
};

(globalThis as Record<string, unknown>).__fmtAnatomy = parsers;
export default parsers;
