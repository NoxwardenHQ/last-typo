"""Norm, main result and traps for Wikipedia. Argument: volume, norm or full.
volume never prints errors; norm never touches 2022-2026."""
import json, glob, collections, math, sys, time
from blind import rate, share
mode = sys.argv[1]
MAIN = ('articles', 'service') + (('user',) if '+user' in sys.argv else ())
SEC = {1: 'articles', 4: 'service', 5: 'service', 3: 'user'}
B = range(2016, 2022)
N = range(2022, 2027)
R = []
seen = collections.defaultdict(set)
dup = set()
for f in sorted(glob.glob('wiki/c*.json')):
    for p, ts, a, ip, L, ns in json.load(open(f)):
        k = (p, ts, a, L[0][0])
        if k in dup:
            continue
        dup.add(k)
        i = len(R)
        R.append((time.gmtime(ts).tm_year, a, ip, L, SEC[ns], p))
        for h, n, e in L:
            if n >= 4:
                seen[h].add(i)
rep = {h for h, s in seen.items() if len(s) >= 3}
raw = collections.Counter()
X = collections.defaultdict(list)
for y, a, ip, L, s, p in R:
    raw[y, s] += sum((l[1] for l in L))
    k = [l for l in L if l[0] not in rep or l[1] < 4]
    n = sum((l[1] for l in k))
    if n:
        X[y].append((a, n, [w for l in k for w in l[2]], s, ip, p))
if mode == 'volume':
    print('files', len(glob.glob('wiki/c*.json')), 'comments', len(R))
    for y in [*B, *N]:
        print(y, {s: '%d words, %d comments, templates %.0f%%' % (sum((d[1] for d in X[y] if d[3] == s)), sum((d[3] == s for d in X[y])), 100 * (1 - sum((d[1] for d in X[y] if d[3] == s)) / max(1, raw[y, s]))) for s in ('articles', 'service', 'user')}, 'main total', sum((d[1] for d in X[y] if d[3] != 'user')))
    sys.exit()

def T(y, keep=lambda d: True, drop=()):
    return [(d[0], d[1], sum((w not in drop for w in d[2]))) for d in X[y] if d[3] in MAIN and keep(d)]
sec = lambda s: lambda d: d[3] == s
Z = {y: rate(T(y)) for y in B}
m = sum((Z[y][0] for y in B)) / 6
print('sections', MAIN, 'mean 2016-21 %.1f per M' % (1000000.0 * m))
ok = True
for y in B:
    r, v, w, e = Z[y]
    d = r / m - 1
    ok &= abs(d) <= 0.15
    print(y, 'words', w, 'errors', e, 'authors', len({x[0] for x in T(y)}), 'rate %.1f +- %.1f' % (1000000.0 * r, 1960000.0 * v ** 0.5), 'off %+.1f%%' % (100 * d), {s: round(1000000.0 * rate(T(y, sec(s)))[0]) for s in ('articles', 'service')}, 'unregistered %.0f%% of words' % (100 * sum((d[1] for d in X[y] if d[3] in MAIN and d[4])) / w))
print('NORM', 'PASS' if ok else 'FAIL')
if mode != 'full':
    sys.exit()
if not ok:
    raise SystemExit('norm failed: 2022-2026 stay unmeasured')
K = json.load(open('lists/kinds.json'))
q = rate([(k, x[3], len(x[4])) for k, x in enumerate((x for f in sorted(glob.glob('out/a3_*.json') + glob.glob('out/r1_*.json')) for x in json.load(open(f)) if x[0] == 'en' and x[1] != 'USER' and x[3]))])

def fit(ys, rs, vs):
    w = [1 / v for v in vs]
    s = sum(w)
    xb = sum((a * b for a, b in zip(w, ys))) / s
    yb = sum((a * b for a, b in zip(w, rs))) / s
    sx = sum((a * (b - xb) ** 2 for a, b in zip(w, ys)))
    b = sum((a * (c - xb) * (d - yb) for a, c, d in zip(w, ys, rs))) / sx
    return (lambda t: (max(yb + b * (t - xb), 1e-06), 1 / s + (t - xb) ** 2 / sx), b)
f3 = lambda h, s: '%.0f%% (%.0f to %.0f)' % (100 * h, 100 * (h - 1.96 * s), 100 * (h + 1.96 * s))

def res(title, keep=lambda d: True, drop=()):
    P = {s: rate([x for y in B for x in T(y, lambda d: d[3] == s and keep(d), drop)]) for s in MAIN}
    F = {}
    for s in MAIN:
        z = [rate(T(y, lambda d: d[3] == s and keep(d), drop)) for y in B]
        F[s] = fit(list(B), [a[0] for a in z], [max(a[1], 1e-14) for a in z])
    print('\n' + title, {s: 'norm %.0f, drift %+.0f a year' % (1000000.0 * P[s][0], 1000000.0 * F[s][1]) for s in MAIN})
    for y in N:
        r, v, w, e = rate(T(y, keep, drop))
        k = {s: sum((x[1] for x in T(y, lambda d: d[3] == s and keep(d)))) / w for s in MAIN}
        o = []
        for g in (lambda s: P[s][:2], lambda s: F[s][0](y)):
            o.append(f3(*share(r, v, sum((k[s] * g(s)[0] for s in MAIN)), sum((k[s] ** 2 * g(s)[1] for s in MAIN)), q[0], q[1])))
        print(y, 'words', w, 'errors', e, 'rate %.0f' % (1000000.0 * r), '| by hand, flat norm', o[0], '| moving norm', o[1])
res('MAIN')
top = [w for w, c in collections.Counter((w for y in B for d in X[y] if d[3] in MAIN for w in d[2])).most_common(10)]
print('\ntop ten', top)
res('WITHOUT TOP TEN', drop=set(top))
old = {d[0] for y in B for d in X[y]}
res('UNREGISTERED', lambda d: d[4])
res('REGISTERED', lambda d: not d[4])
print('\nauthors met before 2022, rates per M', {y: round(1000000.0 * rate(T(y, lambda d: d[0] in old and (not d[4])))[0]) for y in N}, 'others', {y: round(1000000.0 * rate(T(y, lambda d: d[0] not in old))[0]) for y in N})
for s in ('articles', 'service', 'user'):
    Q = [(d[0], d[1], len(d[2])) for y in B for d in X[y] if d[3] == s]
    print(s, 'before AI %.0f' % (1000000.0 * rate(Q)[0]), {y: '%.0f (n%d)' % (1000000.0 * z[0], z[3]) for y in N for z in [rate([(d[0], d[1], len(d[2])) for d in X[y] if d[3] == s])]})
a = collections.Counter((K[w] for y in B for d in X[y] if d[3] in MAIN for w in d[2]))
b = collections.Counter((K[w] for y in (2025, 2026) for d in X[y] if d[3] in MAIN for w in d[2]))
A = sum(a.values())
M = sum(b.values())
chi = 0
df = -1
for k in a:
    if (a[k] + b[k]) * min(A, M) / (A + M) < 5:
        continue
    df += 1
    for c, n in ((a[k], A), (b[k], M)):
        e = (a[k] + b[k]) * n / (A + M)
        chi += (c - e) ** 2 / e
z = ((chi / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
print('kinds before AI / 2025-26, n', A, M, 'p %.3f' % (0.5 * math.erfc(z / math.sqrt(2))), {k: '%.0f/%.0f%%' % (100 * a[k] / A, 100 * b[k] / M) for k in a})
