// Explicit prose corrections applied during build so vendor/ stays untouched (PLAN.md section 5).
// Each entry replaces an exact substring in English field names, values, or descriptions.
export const CORRECTIONS = [
  ['color', 'colour'],
  ['colors', 'colours'],
  ['Color', 'Colour'],
  ['organization', 'organisation'],
  ['serialization', 'serialisation'],
  ['analyze', 'analyse'],
  ['recognized', 'recognised'],
  ['recognizes', 'recognises'],
  ['favorite', 'favourite'],
  ['byte’s', "byte's"],
  ['’', "'"],
  ['This site recomputes', 'This viewer recomputes'],
  ['this site', 'this viewer'],
  ['This site', 'This viewer'],
  [' · —', ''],
  ['—', ', '],
  ['–', '-'],
];

export function applyCorrections(text) {
  let out = text;
  for (const [from, to] of CORRECTIONS) {
    if (['color', 'colors', 'Color', 'organization', 'analyze', 'recognized', 'recognizes', 'favorite'].includes(from)) {
      out = out.replace(new RegExp(`\\b${from}\\b`, 'g'), to);
    } else {
      out = out.split(from).join(to);
    }
  }
  return out;
}
