"""Test 4: make 50 mixtures with secret human shares and seal the answers."""
import json, glob, random, os, hashlib, sys
N, SIZE = (50, 5000000)
seed = os.urandom(8).hex()
R = random.Random(seed)
H = [(a, n, len(e)) for y in (2019, 2020, 2021) for i, t, a, n, e, c in json.load(open(f'hn/main_{y}.json'))]
M = [('c%d' % k, x[3], len(x[4])) for k, x in enumerate((x for f in sorted(glob.glob('out/r1_*.json')) for x in json.load(open(f)) if x[0] == 'en' and x[1] != 'USER' and x[3]))]
print('human pool', sum((x[1] for x in H)), 'machine pool', sum((x[1] for x in M)))
truth = {}

def take(pool, want):
    idx = list(range(len(pool)))
    R.shuffle(idx)
    o = []
    s = 0
    for i in idx:
        if s >= want:
            break
        o.append(pool[i])
        s += pool[i][1]
    return (o, s)
for k in range(N):
    h = R.random()
    a, sa = take(H, h * SIZE)
    b, sb = take(M, (1 - h) * SIZE)
    d = [[hashlib.sha256((seed + x[0]).encode()).hexdigest()[:10], x[1], x[2]] for x in a + b]
    R.shuffle(d)
    json.dump(d, open(f'mix/m{k:02d}.json', 'w'))
    truth[f'm{k:02d}'] = sa / (sa + sb)
s = json.dumps(dict(seed=seed, truth=truth))
open('mix/sealed.json', 'w').write(s)
print('sealed sha256', hashlib.sha256(s.encode()).hexdigest())
