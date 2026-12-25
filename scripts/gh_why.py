"""Exploratory, added after the result: other explanations for the fall in 2026."""
import json, collections, time
B = range(2016, 2022)
G = {y: json.load(open(f'gh/main_{y}.json')) for y in range(2016, 2027)}
seen = collections.defaultdict(set)
for y in G:
    for i in G[y]:
        for h, n, e in i[4]:
            if n >= 4:
                seen[h].add(i[0])
rep = {h for h, s in seen.items() if len(s) >= 3}
X = {}
for y in G:
    o = []
    for i, ts, a, age, L in G[y]:
        k = [l for l in L if l[0] not in rep or l[1] < 4]
        n = sum((l[1] for l in k))
        if n:
            o.append((a, n, sum((len(l[2]) for l in k)), age, ts))
    X[y] = o
r = lambda D: 1000000.0 * sum((d[2] for d in D)) / max(1, sum((d[1] for d in D)))
base = [d for y in B for d in X[y]]
print('A. concentration of words by account')
for y in (2019, 2021, 2023, 2024, 2025, 2026):
    w = collections.Counter()
    c = collections.Counter()
    for d in X[y]:
        w[d[0]] += d[1]
        c[d[0]] += 1
    T = sum(w.values())
    t = [v for _, v in w.most_common()]
    one = {}
    for d in X[y]:
        one.setdefault(d[0], d)
    print(y, 'issues', len(X[y]), 'words/issue median', sorted((d[1] for d in X[y]))[len(X[y]) // 2], 'mean %.0f' % (T / len(X[y])), 'top 10 accounts %.1f%%' % (100 * sum(t[:10]) / T), 'top 100 %.1f%%' % (100 * sum(t[:100]) / T), '| rate all %.0f' % r(X[y]), 'one issue per account %.0f' % r(one.values()), 'accounts with one issue only %.0f' % r([d for d in X[y] if c[d[0]] == 1]))
print('B. by length')
C = [(1, 25), (25, 75), (75, 200), (200, 500), (500, 10 ** 9)]
f = lambda D, c: [d for d in D if c[0] <= d[1] < c[1]]
P = [r(f(base, c)) for c in C]
print('norm   ', ['%d-%s: %.0f' % (c[0], c[1] if c[1] < 1000000000.0 else '', p) for c, p in zip(C, P)])
for y in (2022, 2023, 2024, 2025, 2026):
    S = [sum((d[1] for d in f(X[y], c))) for c in C]
    T = sum(S)
    exp = sum((s / T * p for s, p in zip(S, P)))
    q = 3
    print(y, ['%.0f (n%d, %.0f%% of words)' % (r(f(X[y], c)), sum((d[2] for d in f(X[y], c))), 100 * s / T) for c, s in zip(C, S)], 'expected by length %.0f' % exp, '-> by hand %.0f%%' % (100 * (r(X[y]) - q) / (exp - q)))
print('C. issues, not words: share by hand weighted by issue count')
for y in (2022, 2023, 2024, 2025, 2026):
    n = len(X[y])
    s = sum((len(f(X[y], c)) / n * max(0, (r(f(X[y], c)) - 3) / (p - 3)) for c, p in zip(C, P)))
    print(y, '%.0f%%' % (100 * s))
print('D. by quarter')
for y in (2024, 2025, 2026):
    q = collections.defaultdict(list)
    for d in X[y]:
        q[(time.gmtime(d[4]).tm_mon - 1) // 3 + 1].append(d)
    print(y, {k: '%.0f (n%d, words/issue %.0f, moments %d)' % (r(v), sum((d[2] for d in v)), sum((d[1] for d in v)) / len(v), len({d[4] // 1200 for d in v})) for k, v in sorted(q.items())})
