"""Judge the repeated test 2 against the conditions written beforehand."""
import json, glob, collections, math

def cdf(k, m):
    return sum((math.exp(-m + i * math.log(m) - math.lgamma(i + 1)) for i in range(k + 1))) if m > 0 else 1

def upper(k, q=0.025):
    lo, hi = (k, k + 10 + 6 * math.sqrt(k + 1))
    for _ in range(80):
        m = (lo + hi) / 2
        if cdf(k, m) > q:
            lo = m
        else:
            hi = m
    return hi
LIM = 1.6e-05
R = [x for f in sorted(glob.glob('out/r1_*.json')) for x in json.load(open(f))]
print('parts', len(glob.glob('out/r1_*.json')), 'rows', len(R))
W = collections.Counter()
E = collections.Counter()
T = collections.Counter()
raw = collections.Counter()
kept = collections.Counter()
for L, m, a, n, e, s in R:
    k = ('human' if m == 'USER' else 'model', 'en' if L == 'en' else 'other')
    raw[k] += a
    kept[k] += n
    if L == 'en':
        W[m] += n
        E[m] += len(e)
        T.update(e if m != 'USER' else [])
A = [m for m in W if m != 'USER' and W[m]]
n = sum((W[m] for m in A))
k = sum((E[m] for m in A))
up = 1000000.0 * upper(k) / n
print('models pooled: words %d errors %d rate %.1f upper %.1f per M' % (n, k, 1000000.0 * k / n, up))
print('people in the same chats: words %d errors %d rate %.0f' % (W['USER'], E['USER'], 1000000.0 * E['USER'] / W['USER']))
P = sorted(((1 - cdf(E[m] - 1, LIM * W[m]) if E[m] else 1, m) for m in A))
bad = []
for i, (p, m) in enumerate(P):
    if p <= 0.05 / (len(P) - i):
        bad.append(m)
    else:
        break
print('models', len(A), 'smallest p', [(m, W[m], E[m], round(p, 4)) for p, m in P[:4]], 'over limit by Holm', bad)
for q in raw:
    print(q, 'kept %.1f%% of %d' % (100 * kept[q] / raw[q], raw[q]))
eh = kept['human', 'en'] / raw['human', 'en']
o = (kept['human', 'other'] + kept['model', 'other']) / (raw['human', 'other'] + raw['model', 'other'])
print('1 pooled upper<=16:', up <= 16, '| 2 no model over:', not bad, '| 3 English people >=95%%: %s (%.1f) | 4 other languages <=10%%: %s (%.1f)' % (eh >= 0.95, 100 * eh, o <= 0.1, 100 * o))
print(T.most_common(30))
