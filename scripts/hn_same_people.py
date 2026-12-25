"""Exploratory, added after the result: the same authors before and after 2022, with 2019-2021 as placebo years."""
import json, glob, collections, math, sys, random
from blind import rate, share
B = range(2016, 2022)
G = {y: json.load(open(f'hn/main_{y}.json')) for y in range(2016, 2027)}
Q = [(k, x[3], len(x[4])) for k, x in enumerate((x for f in sorted(glob.glob('out/a3_*.json') + glob.glob('out/r1_*.json')) for x in json.load(open(f)) if x[0] == 'en' and x[1] != 'USER' and x[3]))]
q = rate(Q)[0]
base = collections.defaultdict(lambda: [0, 0])
for y in B:
    for x in G[y]:
        base[x[2]][0] += x[3]
        base[x[2]][1] += len(x[4])
R = random.Random(3)
for y in [2019, 2020, 2021, 2022, 2023, 2024, 2025, 2026]:
    b = base
    if y in B:
        b = collections.defaultdict(lambda: [0, 0])
        for z in B:
            if z != y:
                for x in G[z]:
                    b[x[2]][0] += x[3]
                    b[x[2]][1] += len(x[4])
    now = collections.defaultdict(lambda: [0, 0])
    for x in G[y]:
        now[x[2]][0] += x[3]
        now[x[2]][1] += len(x[4])
    S = [(b[a][0], b[a][1], n, e) for a, (n, e) in now.items() if a in b]
    f = lambda S: (sum((s[3] for s in S)) / sum((s[2] for s in S)) - q) / (sum((s[1] for s in S)) / sum((s[0] for s in S)) - q)
    bs = sorted((f(R.choices(S, k=len(S))) for _ in range(400)))
    print(y, 'placebo' if y in B else '', 'authors', len(S), 'their rate before %.0f' % (1000000.0 * sum((s[1] for s in S)) / sum((s[0] for s in S))), 'now %.0f' % (1000000.0 * sum((s[3] for s in S)) / sum((s[2] for s in S))), 'by hand %.0f%% (%.0f to %.0f)' % (100 * f(S), 100 * bs[10], 100 * bs[-11]))
new = [(x[2], x[3], len(x[4])) for y in B for x in G[y]]
seen = set()
for y in B:
    if y > 2016:
        o = rate([(x[2], x[3], len(x[4])) for x in G[y] if x[2] in seen])
        n = rate([(x[2], x[3], len(x[4])) for x in G[y] if x[2] not in seen])
        print(y, 'met before %.0f' % (1000000.0 * o[0]), 'first met %.0f' % (1000000.0 * n[0]))
    seen |= {x[2] for x in G[y]}
