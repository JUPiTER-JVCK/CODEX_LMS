# Plain-Python stand-in for the three netlists: resistors, one capacitor to ground, DC sources to ground.
import math
import sys

UNITS = (('meg', 1e6), ('k', 1e3), ('m', 1e-3), ('u', 1e-6), ('n', 1e-9), ('p', 1e-12))

def value(text):
    for suffix, factor in UNITS:
        if text.lower().endswith(suffix):
            return float(text[:-len(suffix)]) * factor
    return float(text)

def read(path):
    fixed, res, caps, inside = {'0': 0.0}, [], [], False
    with open(path) as f:
        lines = f.read().splitlines()[1:]            # the first line is the title
    for line in lines:
        w = line.split()
        if not w:
            continue
        if w[0] in ('.control', '.endc'):
            inside = w[0] == '.control'
        elif not inside and w[0][0] in 'Vv':
            fixed[w[1]] = value(w[-1])
        elif not inside and w[0][0] in 'Rr':
            res.append((w[1], w[2], value(w[3])))
        elif not inside and w[0][0] in 'Cc':
            caps.append((w[1], value(w[3])))
    return fixed, res, caps

def solve(fixed, res, extra):
    """Current into every free node adds to zero."""
    free = sorted({n for a, b, _ in res for n in (a, b)} - set(fixed))
    rows = [[0.0] * (len(free) + 1) for _ in free]
    for a, b, r in res:
        for x, y in ((a, b), (b, a)):
            if x in free:
                row = rows[free.index(x)]
                row[free.index(x)] += 1 / r
                if y in free:
                    row[free.index(y)] -= 1 / r
                else:
                    row[-1] += fixed[y] / r
    for node, (conductance, current) in extra.items():
        rows[free.index(node)][free.index(node)] += conductance
        rows[free.index(node)][-1] += current
    for c in range(len(free)):
        for i in range(len(free)):
            if i != c:
                k = rows[i][c] / rows[c][c]
                rows[i] = [p - k * q for p, q in zip(rows[i], rows[c])]
    return {n: rows[i][-1] / rows[i][i] for i, n in enumerate(free)}

fixed, res, caps = read(sys.argv[1])
for node, volts in solve(fixed, res, {}).items():
    print(f'{node} settles at {volts:.3f} V')
if caps:
    node, c = caps[0]
    supply = max(fixed.values())
    final = solve(fixed, res, {})[node]
    if final <= 0.7 * supply:                        # it would wait for ever
        sys.exit(f'{node} never reaches 70% of {supply:g} V: it stops at {final:.3f} V')
    # The resistance the capacitor sees: every source at 0 V, 1 A pushed into its node.
    resistance = solve(dict.fromkeys(fixed, 0.0), res, {node: (0.0, 1.0)})[node]
    t30, t70 = (-resistance * c * math.log(1 - part * supply / final) for part in (0.3, 0.7))
    print(f'30% after {t30:.4g} s, 70% after {t70:.4g} s, rise {t70 - t30:.4g} s')
