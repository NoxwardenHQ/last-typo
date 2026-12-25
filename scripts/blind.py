"""Module with the two formulas used everywhere: rate() clusters the variance by author, share() turns rates into a share.
Run as a script it estimates the blind mixtures without opening the answers."""
import json, glob, collections, sys, math

def rate(D):
    W = E = 0
    A = collections.defaultdict(lambda: [0, 0])
    for a, n, e in D:
        W += n
        E += e
        A[a][0] += n
        A[a][1] += e
    r = E / W
    g = len(A)
    return (r, sum(((e - r * n) ** 2 for n, e in A.values())) / W ** 2 * g / max(1, g - 1), W, E)

def share(r, vr, p, vp, q, vq):
    h = (r - q) / (p - q)
    return (h, math.sqrt(vr + h * h * vp + (1 - h) ** 2 * vq) / (p - q))
if __name__ == '__main__':
    P = [(a, n, len(e)) for y in (2016, 2017, 2018) for i, t, a, n, e, c in json.load(open(f'hn/main_{y}.json'))]
    Q = [('c%d' % k, x[3], len(x[4])) for k, x in enumerate((x for f in sorted(glob.glob('out/a3_*.json')) for x in json.load(open(f)) if x[0] == 'en' and x[1] != 'USER' and x[3]))]
    p, vp, wp, ep = rate(P)
    q, vq, wq, eq = rate(Q)
    print('norm %.1f per M (se %.1f, %d words, %d errors)' % (p * 1000000.0, 1000000.0 * vp ** 0.5, wp, ep), 'machine %.1f (se %.1f)' % (q * 1000000.0, 1000000.0 * vq ** 0.5))
    O = {}
    for f in sorted(glob.glob('mix/m*.json')):
        r, v, w, e = rate(json.load(open(f)))
        h, s = share(r, v, p, vp, q, vq)
        O[f[4:7]] = [h, h - 1.96 * s, h + 1.96 * s]
    json.dump(O, open('mix/estimates.json', 'w'))
    print(len(O), 'estimates written')
