"""Test 3 for Hacker News: is the human rate steady over the given years?"""
import json, sys, collections
from blind import rate
ys = [int(a) for a in sys.argv[1:]]
Z = {}
for y in ys:
    D = [(a, n, len(e)) for i, t, a, n, e, c in json.load(open(f'hn/main_{y}.json'))]
    r, v, w, e = rate(D)
    Z[y] = (r, v ** 0.5, w, e, len({x[0] for x in D}))
m = sum((z[0] for z in Z.values())) / len(Z)
print('mean %.1f per M' % (1000000.0 * m))
for y, z in Z.items():
    print(y, 'words', z[2], 'errors', z[3], 'authors', z[4], 'rate %.1f +- %.1f' % (1000000.0 * z[0], 1960000.0 * z[1]), 'off %+.1f%%' % (100 * (z[0] / m - 1)))
print('PASS' if all((abs(z[0] / m - 1) <= 0.15 for z in Z.values())) else 'FAIL')
