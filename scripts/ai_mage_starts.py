"""Why MAGE looked bad: many of its machine texts begin with a human passage."""
import csv, json, sys, re, collections
from count import clean, words
csv.field_size_limit(10 ** 9)
core = json.load(open('lists/pairs.json'))['core']
W = collections.Counter()
E = collections.Counter()
pre = collections.Counter()
hum = set()
rows = []
fam = lambda m: 'chat/instruct GPT' if m.startswith(('text-dav', 'gpt-3.5')) else 'base/other'
for d in csv.DictReader(open('dl/mage/test.csv', encoding='utf-8-sig')):
    ws = words(clean(d['text'], 'md'))
    if d['label'] == '1':
        hum.add(' '.join(ws[:12]))
    else:
        x = re.search('_machine_(continuation|specified|topical)_(.*)$', d['src'])
        rows.append((x[1], x[2], ws))
for t, m, ws in rows:
    k = (fam(m), t)
    W[k] += len(ws)
    e = [i for i, w in enumerate(ws) if w in core]
    E[k] += len(e)
    pre[k] += sum((i < 32 for i in e))
for k in W:
    print(k, W[k], E[k], 'per M %.0f' % (1000000.0 * E[k] / W[k]), 'in first 32 words', pre[k])
c = [r for r in rows if r[0] == 'continuation']
print('continuations whose first 12 words equal a human text in this file: %d of %d' % (sum((' '.join(r[2][:12]) in hum for r in c)), len(c)))
