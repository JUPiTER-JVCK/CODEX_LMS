// Read or rewrite the vendored TypeScript without running it: t('English', 'Turkish') becomes its English half.
import ts from "typescript";

/** The texts speak of the website they come from. In the book they speak of the book. */
export const here = (s) => s
  .replace(/\bmade for this (site|project)\b/g, "made for File Anatomy")
  .replace(/\b(for|by a script for|by hand for) this (project|site)\b/g, "$1 File Anatomy")
  .replace(/\b([Tt])his site[’']s samples?\b/g, (m, t) => (t === "T" ? "The" : "the") + (m.endsWith("s") && /samples$/.test(m) ? " samples here" : " sample here"))
  .replace(/\bjoined the site later\b/g, "were added to File Anatomy later")
  .replace(/\b(on|to|for) this site\b/g, (m, w) => (w === "on" ? "in" : w) + " this lab")
  .replace(/\b([Tt]he|[Tt]his) site\b/g, "$1 lab")
  .replace(/\bthis project\b/g, "File Anatomy")
  .replace(/\b([Tt])his page\b/g, "$1his sheet");

/** One article as Markdown: without its front matter, and with links that work in the book. A link to a format becomes anatomy:KEY,
 *  one to another article anatomy-article:SLUG. Links to the website's glossary and tools keep only their words. */
export function article(text, formats, validArticles = null) {
  const words = (label, to) => {
    const [, one, two] = /^\/([\w-]+)\/?(?:([\w-]+)\/?)?(?:[#?].*)?$/.exec(to) ?? [];
    if (one === "blog" && two) return !validArticles || validArticles.has(two) ? `[${label}](anatomy-article:${two})` : label;
    return one && !two && formats[one] ? `[${label}](anatomy:${one})` : label;
  };
  const body = here(text.replace(/^---\n[\s\S]*?\n---\n+/, "")).replace(/\[([^\]]+)\]\((\/[^)\s]*)\)/g, (_, label, to) => words(label, to));
  // Remove sentences that refer to the standalone app's Contents tab (not present in this shelf widget).
  // Split only at sentence-ending periods (followed by space/newline/end), not dots inside filenames like .tar.gz.
  return body
    .split("\n")
    .map((line) => {
      if (!/\bContents tab\b/i.test(line)) return line;
      return line
        .split(/(?<=\.)\s+/)
        .filter((sent) => !/\bContents tab\b/i.test(sent))
        .join(" ");
    })
    .join("\n");
}

const isT = (n) => ts.isCallExpression(n) && ts.isIdentifier(n.expression) && n.expression.text === "t" && n.arguments.length === 2;
export const parse = (name, text) => ts.createSourceFile(name, text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.TS);

/** TypeScript source with every t(en, tr) replaced by (en). Comments and layout elsewhere stay. */
export function english(name, text) {
  const out = [];
  let from = 0;
  const src = parse(name, text);
  const visit = (n) => {
    if (!isT(n)) return void ts.forEachChild(n, visit);
    const [en, tr] = n.arguments;
    out.push(text.slice(from, n.getStart(src)), "(");
    from = en.getStart(src);
    visit(en);                                   // a template can hold another t() inside ${}
    out.push(text.slice(from, en.getEnd()), ")");
    from = n.getEnd();
  };
  visit(src);
  out.push(text.slice(from));
  return here(out.join(""));
}

/** The value of a literal expression: strings, templates without holes, +, arrays, objects, numbers, booleans, t(). Throws on anything else. */
export function value(n) {
  if (ts.isParenthesizedExpression(n) || ts.isAsExpression(n)) return value(n.expression);
  if (ts.isStringLiteralLike(n)) return n.text;
  if (ts.isNumericLiteral(n)) return Number(n.text);
  if (n.kind === ts.SyntaxKind.TrueKeyword) return true;
  if (n.kind === ts.SyntaxKind.FalseKeyword) return false;
  if (isT(n)) return here(value(n.arguments[0]));
  if (ts.isArrowFunction(n) && !ts.isBlock(n.body)) return value(n.body);
  if (ts.isBinaryExpression(n) && n.operatorToken.kind === ts.SyntaxKind.PlusToken) return value(n.left) + value(n.right);
  if (ts.isArrayLiteralExpression(n)) return n.elements.map(value);
  if (ts.isObjectLiteralExpression(n)) return Object.fromEntries(n.properties.map((p) => [p.name.text, ts.isShorthandPropertyAssignment(p) ? { ref: p.name.text } : ts.isIdentifier(p.initializer) ? { ref: p.initializer.text } : value(p.initializer)]));
  throw new Error("not a literal: " + ts.SyntaxKind[n.kind] + " " + n.getText().slice(0, 80));
}

/** The initialiser of a top-level const. */
export function constant(src, name) {
  for (const s of src.statements) if (ts.isVariableStatement(s)) for (const d of s.declarationList.declarations) if (d.name.getText(src) === name) return d.initializer;
  throw new Error("no const " + name + " in " + src.fileName);
}
export { ts };
