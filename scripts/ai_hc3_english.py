"""HC3 again with the English filter. Arguments: part number-of-parts"""
import json, sys, re, collections
from eng import english_words, CORE
fix = lambda t: re.sub(" (n't|'s|'re|'ve|'ll|'d|'m)\\b", '\\1', t)
W = collections.Counter()
E = collections.Counter()
a, b = (int(sys.argv[1]), int(sys.argv[2]))
for i, l in enumerate(open('dl/hc3/all.jsonl')):
    if i % b != a:
        continue
    d = json.loads(l)
    for who, k in (('human', 'human_answers'), ('chatgpt', 'chatgpt_answers')):
        for t in d[k]:
            ws = english_words(fix(t), 'md')
            W[who] += len(ws)
            E[who] += sum((w in CORE for w in ws))
print(json.dumps([W, E]))
