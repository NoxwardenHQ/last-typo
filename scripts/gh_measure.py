"""Norm, main result and traps for GitHub. Argument: norm or full"""
import json, glob, collections, math, sys, os
from blind import rate, share
K = json.load(open('lists/kinds.json'))
B = [y for y in range(2016, 2022)]
N = [y for y in range(2022, 2027) if sys.argv[1] == 'full']
G = {y: json.load(open(f'gh/main_{y}.json')) for y in B + N}
seen = collections.defaultdict(set)
for y in G:
    for i in G[y]:
        for h, n, e in i[4]:
            if n >= 4:
                seen[h].add(i[0])
rep = {h for h, s in seen.items() if len(s) >= 3}

def rows(y, drop=()):
    o = []
    for i, ts, a, age, L in G[y]:
        k = [l for l in L if l[0] not in rep or l[1] < 4]
        n = sum((l[1] for l in k))
        if n:
            o.append((a, n, [w for l in k for w in l[2] if w not in drop], age))
    return o

def tab(drop=(), show=True):
    X = {y: rows(y, drop) for y in G}
    Z = {}
    for y in G:
        D = [(a, n, len(e)) for a, n, e, g in X[y]]
        Z[y] = rate(D)
        S = {s: rate([(a, n, len(e)) for a, n, e, g in X[y] if (g < 365) == s]) for s in (True, False)}
        Z[y] = (*Z[y], S)
    return (X, Z)
X, Z = tab()
raw = {y: sum((l[1] for i in G[y] for l in i[4])) for y in G}
m = sum((Z[y][0] for y in B)) / len(B)
print('mean of 2016-21: %.1f per M' % (1000000.0 * m))
ok = True
for y in B:
    r, v, w, e, S = Z[y]
    d = r / m - 1
    ok &= abs(d) <= 0.15
    print(y, 'words', w, 'templates dropped %.0f%%' % (100 * (1 - w / raw[y])), 'errors', e, 'authors', len({x[0] for x in X[y]}), 'rate %.1f +- %.1f' % (1000000.0 * r, 1960000.0 * v ** 0.5), 'off %+.1f%%' % (100 * d), '| new accounts %.0f (%.0f%% of words) old %.0f' % (1000000.0 * S[True][0], 100 * S[True][2] / w, 1000000.0 * S[False][0]))
print('NORM', 'PASS' if ok else 'FAIL')
if N:
    Q = [(k, x[3], len(x[4])) for k, x in enumerate((x for f in sorted(glob.glob('out/a3_*.json') + glob.glob('out/r1_*.json')) for x in json.load(open(f)) if x[0] == 'en' and x[1] != 'USER' and x[3]))]
    q = rate(Q)

    def fit(ys, rs, vs):
        w = [1 / v for v in vs]
        s = sum(w)
        xb = sum((a * b for a, b in zip(w, ys))) / s
        yb = sum((a * b for a, b in zip(w, rs))) / s
        sx = sum((a * (b - xb) ** 2 for a, b in zip(w, ys)))
        b = sum((a * (c - xb) * (d - yb) for a, c, d in zip(w, ys, rs))) / sx
        return (lambda t: (max(yb + b * (t - xb), 1e-06), 1 / s + (t - xb) ** 2 / sx), b)

    def res(X, Z, title):
        P = {s: rate([(a, n, len(e)) for y in B for a, n, e, g in X[y] if (g < 365) == s]) for s in (True, False)}
        F = {s: fit(B, [Z[y][4][s][0] for y in B], [Z[y][4][s][1] for y in B]) for s in (True, False)}
        print('\n' + title, '| flat norm new %.0f old %.0f' % (1000000.0 * P[True][0], 1000000.0 * P[False][0]), '| yearly drift new %+.0f old %+.0f per M' % (1000000.0 * F[True][1], 1000000.0 * F[False][1]))
        for y in N:
            r, v, w, e, S = Z[y]
            k = S[True][2] / w
            f = []
            for g in (lambda s: P[s][:2], lambda s: F[s][0](y)):
                a, b = (g(True), g(False))
                h, s = share(r, v, k * a[0] + (1 - k) * b[0], k * k * a[1] + (1 - k) ** 2 * b[1], q[0], q[1])
                f.append('%.0f%% (%.0f to %.0f)' % (100 * h, 100 * (h - 1.96 * s), 100 * (h + 1.96 * s)))
            t = [(lambda h, s: '%.0f%% (%.0f to %.0f)' % (100 * h, 100 * (h - 1.96 * s), 100 * (h + 1.96 * s)))(*share(S[s][0], S[s][1], P[s][0], P[s][1], q[0], q[1])) for s in (True, False)]
            print(y, 'words', w, 'dropped %.0f%%' % (100 * (1 - w / raw[y])), 'errors', e, 'authors', len({x[0] for x in X[y]}), 'rate %.0f' % (1000000.0 * r), '| by hand, flat norm', f[0], '| falling norm', f[1], '| new acc.', t[0], '(%.0f%% of words)' % (100 * k), 'old', t[1])
    res(X, Z, 'MAIN')
    top = [w for w, c in collections.Counter((w for y in B for a, n, e, g in X[y] for w in e)).most_common(10)]
    print('\ntop ten', top)
    res(*tab(set(top)), 'WITHOUT TOP TEN')
    for lab, yy in (('2022-25', (2022, 2023, 2024, 2025)), ('2026', (2026,))):
        a = collections.Counter((K[w] for y in B for x in X[y] for w in x[2]))
        b = collections.Counter((K[w] for y in yy for x in X[y] for w in x[2]))
        A = sum(a.values())
        M = sum(b.values())
        chi = 0
        df = -1
        o = []
        for k in a:
            if (a[k] + b[k]) * min(A, M) / (A + M) < 5:
                continue
            df += 1
            o.append('%s %.0f/%.0f%%' % (k, 100 * a[k] / A, 100 * b[k] / M))
            for c, n in ((a[k], A), (b[k], M)):
                e = (a[k] + b[k]) * n / (A + M)
                chi += (c - e) ** 2 / e
        z = ((chi / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
        print('\nkinds, before AI /', lab, 'n', A, M, 'p %.3f' % (0.5 * math.erfc(z / math.sqrt(2))), '; '.join(o))
