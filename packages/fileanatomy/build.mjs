// Builder for packages/fileanatomy (J6a + J6b: 13 formats; udf omitted).
// Uses root esbuild and TypeScript AST transform to drop Turkish strings and tour() bodies
// and apply British-spelling/style corrections without modifying vendor/.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { gzipSync, gunzipSync } from 'node:zlib';
import { build } from 'esbuild';
import ts from 'typescript';
import { applyCorrections } from './corrections.mjs';

const here = path.dirname(fileURLToPath(import.meta.url));
const outPack = path.join(here, '../../src/packs/anatomy.js.gz');

function stripTurkishAndTour(source, filePath) {
  const base = path.basename(filePath);
  const sf = ts.createSourceFile(filePath, source, ts.ScriptTarget.ES2022, true, ts.ScriptKind.TS);

  const transformer = (ctx) => {
    const f = ctx.factory;

    const correctExpr = (expr) => {
      if (ts.isStringLiteral(expr)) return f.createStringLiteral(applyCorrections(expr.text));
      if (ts.isNoSubstitutionTemplateLiteral(expr)) return f.createNoSubstitutionTemplateLiteral(applyCorrections(expr.text));
      if (ts.isTemplateExpression(expr)) {
        const head = f.createTemplateHead(applyCorrections(expr.head.text));
        const spans = expr.templateSpans.map((sp) => {
          const lit = ts.isTemplateMiddle(sp.literal)
            ? f.createTemplateMiddle(applyCorrections(sp.literal.text))
            : f.createTemplateTail(applyCorrections(sp.literal.text));
          return f.createTemplateSpan(correctExpr(sp.expression), lit);
        });
        return f.createTemplateExpression(head, spans);
      }
      if (ts.isConditionalExpression(expr)) {
        return f.updateConditionalExpression(
          expr,
          ts.visitNode(expr.condition, visit),
          expr.questionToken,
          correctExpr(expr.whenTrue),
          expr.colonToken,
          correctExpr(expr.whenFalse),
        );
      }
      return ts.visitNode(expr, visit);
    };

    const visit = (node) => {
      // Empty tour() function bodies while keeping call sites (ogg.ts runs walk() inside tour(...))
      if (ts.isFunctionDeclaration(node) && node.name?.text === 'tour') {
        return f.updateFunctionDeclaration(
          node,
          node.modifiers,
          node.asteriskToken,
          node.name,
          node.typeParameters,
          node.parameters,
          node.type,
          f.createBlock([], false),
        );
      }
      // Strip the second (Turkish) argument from t(en, tr) calls and correct the English string
      if (ts.isCallExpression(node) && ts.isIdentifier(node.expression) && node.expression.text === 't' && node.arguments.length === 2) {
        return f.updateCallExpression(node, node.expression, node.typeArguments, [correctExpr(node.arguments[0])]);
      }
      // xz.ts helper calls that carry Turkish outside t()
      if (base === 'xz.ts' && ts.isCallExpression(node) && ts.isIdentifier(node.expression)) {
        const nm = node.expression.text;
        if (nm === 'badStep' && node.arguments.length === 3) {
          return f.updateCallExpression(node, node.expression, node.typeArguments, [
            ts.visitNode(node.arguments[0], visit),
            correctExpr(node.arguments[1]),
            f.createStringLiteral(''),
          ]);
        }
        if ((nm === 'broken' || nm === 'name') && node.arguments.length === 2) {
          return f.updateCallExpression(node, node.expression, node.typeArguments, [
            correctExpr(node.arguments[0]),
            f.createStringLiteral(''),
          ]);
        }
      }
      // javaClass.ts ACC_* tuples [mask, name, en, tr]
      if (base === 'javaClass.ts' && ts.isArrayLiteralExpression(node) && node.elements.length === 4) {
        const [e0, e1, e2, e3] = node.elements;
        if (ts.isStringLiteral(e1) && ts.isStringLiteral(e2) && ts.isStringLiteral(e3) && e1.text.startsWith('ACC_')) {
          return f.updateArrayLiteralExpression(node, [e0, e1, correctExpr(e2), f.createStringLiteral('')]);
        }
      }
      // jvm-ops.ts, wasm-ops.ts, dicom.ts, aiff.ts, caf.ts, wav.ts, iso.ts [en, tr] tuples
      if (['jvm-ops.ts', 'wasm-ops.ts', 'dicom.ts', 'aiff.ts', 'caf.ts', 'wav.ts', 'iso.ts'].includes(base)
          && ts.isArrayLiteralExpression(node) && node.elements.length === 2) {
        const [e0, e1] = node.elements;
        if (ts.isStringLiteral(e0) && ts.isStringLiteral(e1)) {
          return f.updateArrayLiteralExpression(node, [correctExpr(e0), f.createStringLiteral('')]);
        }
      }
      // dicom.ts tag table 4-tuples [tag, vr, en, tr]
      if (base === 'dicom.ts' && ts.isArrayLiteralExpression(node) && node.elements.length === 4) {
        const [e0, e1, e2, e3] = node.elements;
        if (ts.isStringLiteral(e1) && ts.isStringLiteral(e2) && ts.isStringLiteral(e3)) {
          return f.updateArrayLiteralExpression(node, [e0, e1, correctExpr(e2), f.createStringLiteral('')]);
        }
      }
      // Fallback: strip any remaining literal containing Turkish diacritics
      if (ts.isStringLiteral(node) && /[ığüşöçİĞÜŞÖÇ]/.test(node.text)) {
        return f.createStringLiteral('');
      }
      if (ts.isNoSubstitutionTemplateLiteral(node) && /[ığüşöçİĞÜŞÖÇ]/.test(node.text)) {
        return f.createNoSubstitutionTemplateLiteral('');
      }
      return ts.visitEachChild(node, visit, ctx);
    };
    return (root) => ts.visitNode(root, visit);
  };

  const res = ts.transform(sf, [transformer]);
  const printer = ts.createPrinter({ removeComments: true });
  return printer.printFile(res.transformed[0]);
}

const stripPlugin = {
  name: 'fileanatomy-strip',
  setup(b) {
    // Keep fflate stubbed: readers cannot drop files into this lab, and note.7z uses Copy.
    b.onResolve({ filter: /^fflate$/ }, () => ({ path: 'fflate', namespace: 'stub' }));
    b.onLoad({ filter: /.*/, namespace: 'stub' }, () => ({
      contents: 'export class Unzlib { constructor() { throw new Error("fflate Unzlib not included in this pack"); } }',
      loader: 'js',
    }));
    b.onLoad({ filter: /vendor[\\/]src[\\/].*\.ts$/ }, (args) => {
      let code = fs.readFileSync(args.path, 'utf8');
      if (args.path.endsWith(path.join('core', 'i18n.ts'))) {
        code = `
          export type Lang = 'en';
          export type T = (en: string, _tr?: string) => string;
          export const translator = (_lang: Lang): T => (en) => en;
          export const locale = (_lang: Lang) => 'en-US';
        `;
      } else if (args.path.endsWith(path.join('formats', 'wasm-ops.ts'))) {
        // javaClass.ts imports only floatText from wasm-ops.ts; drop the unused WebAssembly table.
        const m = code.match(/export function floatText[\s\S]*?\n\}/);
        if (!m) throw new Error('floatText not found in wasm-ops.ts');
        code = m[0] + '\n';
      } else {
        if (args.path.endsWith(path.join('core', 'bytes.ts'))) {
          // Fix singular/plural bug in by() at build time without editing vendor/.
          code = code.replace("x + ' byte'", "(x === 1 ? '1 byte' : x + ' bytes')");
          code = code.replace('`${x} byte`', "(x === 1 ? '1 byte' : x + ' bytes')");
        }
        if (args.path.endsWith(path.join('formats', 'iso.ts'))) {
          code = code.replaceAll("'8 byte'", "'8 bytes'");
        }
        code = stripTurkishAndTour(code, args.path);
      }
      return { contents: code, loader: 'ts', resolveDir: path.dirname(args.path) };
    });
  },
};

const NOTE = '/* GENERATED by packages/fileanatomy (J6a + J6b: flac, ogg, aac, mkv, xz, sevenzip, class, tiff, aiff, caf, rf64, iso, dicom; udf omitted). Adapted from File Anatomy, Apache-2.0, Copyright 2026 CycleChain; modified at build time to drop Turkish text and tour() bodies, apply British spelling corrections and pad checksum hex widths. Full LICENSE and NOTICE in packages/fileanatomy/. */\n';

const r = await build({
  entryPoints: [path.join(here, 'src/adapter.ts')],
  bundle: true,
  write: false,
  format: 'iife',
  target: 'es2020',
  minify: true,
  legalComments: 'none',
  charset: 'utf8',
  logLevel: 'error',
  plugins: [stripPlugin],
});

const js = NOTE + r.outputFiles[0].text;
const gz = gzipSync(js, { level: 9 });
fs.mkdirSync(path.dirname(outPack), { recursive: true });
const same = fs.existsSync(outPack) && gunzipSync(fs.readFileSync(outPack)).toString('utf8') === js;
if (!same) fs.writeFileSync(outPack, gz);

const turkishHits = (js.match(/[ığüşöçİĞÜŞÖÇ]/g) || []).length;
const thisSiteHit = /this site/i.test(js);
console.log(`pack (J6a + J6b, 13 formats): ${(js.length / 1024).toFixed(1)} KB minified (${js.length} B), ${(gz.length / 1024).toFixed(1)} KB gzipped (${gz.length} B)${same ? ' (unchanged)' : ''}`);
console.log(`turkish chars: ${turkishHits}, "this site": ${thisSiteHit}`);
if (turkishHits > 0 || thisSiteHit) {
  process.exitCode = 1;
}
