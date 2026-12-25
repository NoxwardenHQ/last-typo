"""MAGE with the English filter and without the human beginnings."""
import csv, json, sys, re, collections
from eng import english_words, CORE
csv.field_size_limit(10 ** 9)
W = collections.Counter()
E = collections.Counter()
H = collections.Counter()
He = collections.Counter()
top = collections.defaultdict(collections.Counter)
for d in csv.DictReader(open('dl/mage/test.csv', encoding='utf-8-sig')):
    ws = english_words(d['text'], 'md')
    if d['label'] == '1':
        k = d['src'].split('_human')[0]
        H[k] += len(ws)
        He[k] += sum((w in CORE for w in ws))
        continue
    dom, t, m = re.match('(.*)_machine_(continuation|specified|topical)_(.*)$', d['src']).groups()
    ws = ws[40:] if t == 'continuation' else ws
    k = (m, 'after human start' if t == 'continuation' else 'own text')
    W[k] += len(ws)
    e = [w for w in ws if w in CORE]
    E[k] += len(e)
    top[k].update(e)
print('human all domains per M %.0f' % (1000000.0 * sum(He.values()) / sum(H.values())))
g = lambda f: (sum((W[k] for k in W if f(k))), sum((E[k] for k in W if f(k))))
gpt = lambda m: m.startswith(('text-dav', 'gpt-3.5'))
for n, f in (('GPT own text', lambda k: gpt(k[0]) and k[1] == 'own text'), ('GPT after human start', lambda k: gpt(k[0]) and k[1] != 'own text'), ('other models', lambda k: not gpt(k[0]))):
    a, b = g(f)
    print(n, a, b, 'per M %.1f' % (1000000.0 * b / a))
for k in sorted(W, key=lambda k: -E[k] / max(1, W[k]))[:12]:
    print(k[0], W[k], E[k], 'per M %.0f' % (1000000.0 * E[k] / W[k]), top[k].most_common(4))
