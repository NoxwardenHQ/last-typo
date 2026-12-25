"""First count for MAGE (models of 2019-2023), before the English filter."""
import csv, json, sys, re, collections
from count import clean, words
csv.field_size_limit(10 ** 9)
core = json.load(open('lists/pairs.json'))['core']
W = collections.Counter()
E = collections.Counter()
T = collections.defaultdict(collections.Counter)
for d in csv.DictReader(open('dl/mage/test.csv', encoding='utf-8-sig')):
    s = d['src']
    m = 'HUMAN ' + s.split('_human')[0] if d['label'] == '1' else re.sub('^.*_machine_(continuation|specified|topical)_', '', s)
    ws = words(clean(d['text'], 'md'))
    W[m] += len(ws)
    for w in ws:
        if w in core:
            E[m] += 1
            T[m][w] += 1
for m in sorted(W, key=lambda m: -E[m] / W[m]):
    print('mage', m, W[m], E[m], 'per M %.0f' % (1000000.0 * E[m] / W[m]))
