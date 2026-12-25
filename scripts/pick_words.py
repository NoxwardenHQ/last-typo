"""Count the training comments and see which listed misspellings occur. Writes lists/train_counts.json.
Reads /usr/share/dict/words; ours is the one shipped with macOS."""
import json, sys, collections
from count import clean, words
D = set((w.strip().lower() for w in open('/usr/share/dict/words')))
P = {}
for l in open('lists/wp.txt'):
    if '->' in l and (not l.startswith('<')):
        a, b = l.strip().split('->', 1)
        a = a.strip().lower()
        if a.isalpha():
            P[a] = [x.strip().lower() for x in b.split(',')]
C = collections.Counter()
per = {}
N = 0
doc = collections.Counter()
yr = collections.defaultdict(collections.Counter)
for y in range(2016, 2022):
    w = 0
    for i, ts, au, t in json.load(open(f'hn/train_{y}.json')):
        ws = words(clean(t, 'html'))
        w += len(ws)
        C.update(ws)
        doc.update(set(ws))
        yr[y].update((x for x in ws if x in P))
    per[y] = w
    N += w
json.dump({'C': C, 'per': per}, open('lists/train_counts.json', 'w'))
hit = [(C[a], a, P[a], a in D) for a in P if C[a]]
hit.sort(reverse=True)
print('pairs in list', len(P), 'words', N, per, 'types seen', len(hit), 'in dictionary', sum((h[3] for h in hit)))
print('IN DICT:', [(a, c) for c, a, b, d in hit if d][:60])
ok = [h for h in hit if not h[3]]
print('kept types', len(ok), 'tokens', sum((h[0] for h in ok)), 'top200 tokens', sum((h[0] for h in ok[:200])), 'per million %.0f' % (1000000.0 * sum((h[0] for h in ok)) / N))
print(' '.join((f"{a}>{'|'.join(b)}:{c}" for c, a, b, d in ok[:330])))
for y in per:
    print(y, 'per million %.0f' % (1000000.0 * sum((yr[y][a] for c, a, b, d in ok)) / per[y]))
