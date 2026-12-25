"""The count that FAILED test 2: 2025 chat models, first Arena file, no English filter. Arguments: first and last row group"""
import json, sys, collections, pyarrow.parquet as pq
from count import clean, words
lo, hi = (int(sys.argv[1]), int(sys.argv[2]))
core = json.load(open('lists/pairs.json'))['core']
f = pq.ParquetFile('dl/arena/part0.parquet')
R = []
txt = lambda m: ' \n'.join((c.get('text') or '' for c in m['content'] or [] if c.get('type') == 'text')) if not isinstance(m['content'], str) else m['content']
for g in range(lo, hi):
    for r in f.read_row_group(g, columns=['model_a', 'model_b', 'conversation_a', 'conversation_b', 'language']).to_pylist():
        if r['language'] != 'en':
            continue
        U = [words(clean(txt(m), 'md')) for m in r['conversation_a'] if m['role'] == 'user']
        us = set((w for u in U for w in u if w in core))
        R.append(['USER', sum(map(len, U)), [w for u in U for w in u if w in core], []])
        for s in 'ab':
            ws = [w for m in r['conversation_' + s] if m['role'] == 'assistant' for w in words(clean(txt(m), 'md'))]
            e = [w for w in ws if w in core]
            R.append([r['model_' + s], len(ws), e, [w for w in e if w in us]])
json.dump(R, open(f'out/arena_{lo}.json', 'w'))
