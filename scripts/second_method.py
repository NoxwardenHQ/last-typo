"""Test 5: estimate the share from the mix of common words and compare it with the misspellings."""
import json, random, collections, sys, math
from blind import rate, share
L = lambda fs: [x for f in fs for x in json.load(open('bag/' + f + '.json'))]

def dist(D):
    c = [0.5] * 2000
    for d in D:
        for i, n in d[3]:
            c[i] += n
    s = sum(c)
    return [x / s for x in c]
Pr = dist(L(['hn_2016', 'hn_2017', 'hn_2018']))
Qr = dist(L(['ai0_3', 'ai0_9']))
H = L(['hn_2019', 'hn_2020', 'hn_2021'])
M = L(['ai1_3', 'ai1_9'])
P = [(a, n, len(e)) for y in (2016, 2017, 2018) for i, t, a, n, e, c in json.load(open(f'hn/main_{y}.json'))]
p = rate(P)
import glob
Q = [(k, x[3], len(x[4])) for k, x in enumerate((x for f in sorted(glob.glob('out/a3_*.json')) for x in json.load(open(f)) if x[0] == 'en' and x[1] != 'USER' and x[3]))]
q = rate(Q)
R = random.Random(77)
hv = sum((d[1] for d in H))
mv = sum((d[1] for d in M))
print('pools', hv, mv)
size = min(hv, mv) * 0.95
gap = []
e1 = []
e2 = []
for k in range(20):
    h = (k + R.random()) / 20
    out = []
    w = [0, 0]
    for j, (pool, want) in enumerate(((H, h * size), (M, (1 - h) * size))):
        R.shuffle(pool)
        for d in pool:
            if w[j] >= want:
                break
            out.append(d)
            w[j] += d[1]
    t = w[0] / sum(w)
    c = [0] * 2000
    tot = 0
    for d in out:
        for i, n in d[3]:
            c[i] += n
    x = 0.5
    for _ in range(200):
        x = sum((n * x * a / (x * a + (1 - x) * b) for n, a, b in zip(c, Pr, Qr) if n)) / sum(c)
    r = rate([(d[0], d[1], d[2]) for d in out])
    y, s = share(r[0], r[1], p[0], p[1], q[0], q[1])
    e1.append(abs(y - t) * 100)
    e2.append(abs(x - t) * 100)
    gap.append(abs(x - y) * 100)
    print('true %.2f misspellings %.2f +-%.2f words %.2f' % (t, y, 1.96 * s, x))
print('mean abs error: misspellings %.1f, word mix %.1f; mean gap %.1f, over 15 points: %d of 20' % (sum(e1) / 20, sum(e2) / 20, sum(gap) / 20, sum((g > 15 for g in gap))))
