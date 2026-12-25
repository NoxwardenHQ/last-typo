"""Main result for Hacker News and the three traps written down beforehand."""
import json, glob, collections, math, sys
from blind import rate, share
K = json.load(open('lists/kinds.json'))
B = range(2016, 2022)
N = range(2022, 2027)
G = {y: json.load(open(f'hn/main_{y}.json')) for y in [*B, *N]}
Q = [(k, x[3], len(x[4])) for k, x in enumerate((x for f in sorted(glob.glob('out/a3_*.json') + glob.glob('out/r1_*.json')) for x in json.load(open(f)) if x[0] == 'en' and x[1] != 'USER' and x[3]))]
q = rate(Q)

def run(name, keep=lambda x: True, drop=()):
    f = lambda y: [(x[2], x[3], sum((w not in drop for w in x[4]))) for x in G[y] if keep(x)]
    p = rate([d for y in B for d in f(y)])
    print('\n' + name, '| norm %.1f (se %.1f)' % (1000000.0 * p[0], 1000000.0 * p[1] ** 0.5))
    for y in N:
        r = rate(f(y))
        h, s = share(r[0], r[1], p[0], p[1], q[0], q[1])
        print(y, 'words', r[2], 'errors', r[3], 'rate %.1f' % (1000000.0 * r[0]), 'by hand %.0f%% (%.0f to %.0f)' % (100 * h, 100 * (h - 1.96 * s), 100 * (h + 1.96 * s)))
run('ALL')
old = {x[2] for y in B for x in G[y]} | {__import__('hashlib').sha256(('s' + str(x[2])).encode()).hexdigest()[:12] for y in B for x in json.load(open(f'hn/train_{y}.json'))}
run('AUTHORS SEEN 2016-2021', lambda x: x[2] in old)
run('norm all, OTHER AUTHORS', lambda x: x[1] < 1640995200 or x[2] not in old)
top = [w for w, c in collections.Counter((w for y in B for x in G[y] for w in x[4])).most_common(10)]
print('\ntop ten', top)
run('WITHOUT TOP TEN', drop=set(top))
a = collections.Counter((K[w] for y in B for x in G[y] for w in x[4]))
b = collections.Counter((K[w] for y in (2025, 2026) for x in G[y] for w in x[4]))
A = sum(a.values())
Bn = sum(b.values())
chi = 0
df = 0
for k in a:
    if a[k] + b[k] < 20:
        continue
    df += 1
    for o, n in ((a[k], A), (b[k], Bn)):
        e = (a[k] + b[k]) * n / (A + Bn)
        chi += (o - e) ** 2 / e
    print('%-28s 2016-21 %.1f%%  2025-26 %.1f%%' % (k, 100 * a[k] / A, 100 * b[k] / Bn))
df -= 1
z = ((chi / df) ** (1 / 3) - (1 - 2 / (9 * df))) / math.sqrt(2 / (9 * df))
print('chi2 %.1f df %d p %.3f' % (chi, df, 0.5 * math.erfc(z / math.sqrt(2))))
c = {y: sum((len(x[5]) for x in G[y])) / sum((x[3] for x in G[y])) * 1000000.0 for y in G}
print('casual forms per M', {y: round(v) for y, v in c.items()})
