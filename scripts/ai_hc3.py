"""First count for HC3 (people and ChatGPT), before the English filter."""
import json, sys, re, collections
from count import clean, words
P = json.load(open('lists/pairs.json'))
core = P['core']
W = collections.Counter()
E = collections.Counter()
T = collections.defaultdict(collections.Counter)
fix = lambda t: re.sub(" (n't|'s|'re|'ve|'ll|'d|'m)\\b", '\\1', t)
for l in open('dl/hc3/all.jsonl'):
    d = json.loads(l)
    for who, k in (('human', 'human_answers'), ('chatgpt', 'chatgpt_answers')):
        for t in d[k]:
            ws = words(clean(fix(t), 'md'))
            key = (who, d['source'])
            W[key] += len(ws)
            for w in ws:
                if w in core:
                    E[key] += 1
                    T[who][w] += 1
for k in sorted(W):
    print('hc3', *k, W[k], E[k], 'per M %.0f' % (1000000.0 * E[k] / max(1, W[k])))
for w in T:
    print(w, T[w].most_common(25))
