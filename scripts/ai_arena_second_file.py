"""Repeat of test 2 on a file nobody had opened. Arguments: first and last row group"""
import json, sys, pyarrow.parquet as pq
from count import clean, words
from eng import english_words, CORE
lo, hi = (int(sys.argv[1]), int(sys.argv[2]))
f = pq.ParquetFile('dl/arena1/part1.parquet')
R = []
txt = lambda m: ' \n'.join((c.get('text') or '' for c in m['content'] or [] if c.get('type') == 'text'))
for g in range(lo, min(hi, f.num_row_groups)):
    for r in f.read_row_group(g, columns=['evaluation_session_id', 'model_a', 'model_b', 'conversation_a', 'conversation_b', 'language']).to_pylist():
        L = r['language']
        if L not in ('en', 'fr', 'pt', 'pl', 'es', 'de', 'it', 'id', 'nl'):
            continue
        for who, ms in [('USER', [m for m in r['conversation_a'] if m['role'] == 'user'])] + [(r['model_' + s], [m for m in r['conversation_' + s] if m['role'] == 'assistant']) for s in 'ab']:
            T = [txt(m) for m in ms]
            raw = sum((len(words(clean(t, 'md'))) for t in T))
            w = [x for t in T for x in english_words(t, 'md')]
            R.append([L, who, raw, len(w), [x for x in w if x in CORE], r['evaluation_session_id']])
json.dump(R, open(f'out/r1_{lo}.json', 'w'))
