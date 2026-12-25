"""Test 4: open the sealed answers and compare them with the estimates."""
import json, hashlib
s = open('mix/sealed.json').read()
print('sealed sha256', hashlib.sha256(s.encode()).hexdigest())
T = json.loads(s)['truth']
O = json.load(open('mix/estimates.json'))
d = [(O[k][0] - T[k]) * 100 for k in T]
c = sum((O[k][1] <= T[k] <= O[k][2] for k in T))
print('mean abs error %.1f points, bias %+.1f, worst %.1f, covered %d of %d, mean half-width %.1f' % (sum(map(abs, d)) / len(d), sum(d) / len(d), max(map(abs, d)), c, len(d), sum(((v[2] - v[1]) * 50 for v in O.values())) / len(O)))
for lo in (0, 0.25, 0.5, 0.75):
    k = [x for x in T if lo <= T[x] < lo + 0.25]
    print('share %.2f-%.2f' % (lo, lo + 0.25), len(k), 'bias %+.1f' % (sum(((O[x][0] - T[x]) * 100 for x in k)) / max(1, len(k))))
print('PASS' if sum(map(abs, d)) / len(d) <= 5 and c >= 45 else 'FAIL')
