"""Test 5: word counts per document. Arguments: hn YEAR, or ai FILE ROW-GROUP"""
import json, sys, collections
from eng import english_words, CORE
C = json.load(open('lists/vocabulary.json'))
V = {w: i for i, (w, c) in enumerate(sorted(((w, c) for w, c in C.items() if w not in CORE), key=lambda x: -x[1])[:2000])}

def bag(t, k):
    w = english_words(t, k)
    c = collections.Counter((V[x] for x in w if x in V))
    return [len(w), sum((x in CORE for x in w)), list(c.items())]
kind = sys.argv[1]
O = []
if kind == 'hn':
    for i, ts, a, t in json.load(open(f'hn/train_{sys.argv[2]}.json')):
        b = bag(t, 'html')
        b[0] and O.append([a] + b)
    json.dump(O, open(f'bag/hn_{sys.argv[2]}.json', 'w'))
else:
    import pyarrow.parquet as pq
    p, g = (sys.argv[2], int(sys.argv[3]))
    f = pq.ParquetFile({'0': 'dl/arena/part0.parquet', '1': 'dl/arena1/part1.parquet'}[p])
    for r in f.read_row_group(g, columns=['id', 'conversation_a', 'conversation_b', 'language']).to_pylist():
        if r['language'] != 'en':
            continue
        for s in 'ab':
            b = bag(' \n'.join((c.get('text') or '' for m in r['conversation_' + s] if m['role'] == 'assistant' for c in m['content'] or [] if c.get('type') == 'text')), 'md')
            b[0] and O.append([r['id'] + s] + b)
    json.dump(O, open(f'bag/ai{p}_{g}.json', 'w'))
print(sys.argv[1:], len(O), sum((x[1] for x in O)))
