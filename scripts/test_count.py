"""Test the counter: 15 hand-made cases, then known numbers of planted misspellings in training comments."""
import json, random, sys
from count import clean, words
P = json.load(open('lists/pairs.json'))
core = P['core']
ok = 0
bad = []

def n(t, k):
    return sum((w in core for w in words(clean(t, k))))
T = [('I did not recieve it, and it occured twice.', 'html', 2), ('<p>I did not <i>recieve</i> it.</p><pre><code>recieve()</code></pre>', 'html', 1), ('&gt; you recieve mail\nI receive mail', 'html', 0), ('see <a href="http://x.com/recieve">http://x.com/recieve</a> now', 'html', 0), ('```\nrecieve = 1\n```\nIt was seperate.', 'md', 1), ('use `recieve` or Recieve', 'md', 1), ('> recieve\n\nfine', 'md', 0), ('recieveData and recieve_data and obj.recieve', 'md', 0), ('RECIEVE seperate/recieve, “occured”', 'md', 4), ('[recieve](http://a.b/seperate) text', 'md', 1), ('| recieve | table |\nok', 'md', 0), ('    recieve indented code\nok', 'md', 0), ('<!-- recieve template --> ok', 'md', 0), ('well—recieve', 'md', 1), ("didn't recieve's", 'md', 0)]
for t, k, e in T:
    g = n(t, k)
    ok += g == e
    if g != e:
        bad.append((t, k, 'expected', e, 'got', g))
print('hand cases', ok, 'of', len(T), bad)
R = random.Random(7)
H = [clean(x[3], 'html') for x in json.load(open('hn/train_2018.json'))[:3000]]
inv = {}
for a, b in core.items():
    for x in b:
        if x.isalpha():
            inv.setdefault(x, []).append(a)
miss = 0
for trial, p in enumerate((0, 0.0005, 0.002, 0.01, 0.05)):
    planted = got = 0
    for t in H:
        ws = [w for w in words(t) if w not in core]
        for i, w in enumerate(ws):
            if w in inv and R.random() < p:
                ws[i] = R.choice(inv[w])
                planted += 1
        got += n(' '.join(ws), 'html')
    miss += planted != got
    print('planted', planted, 'counted', got)
print('ALL MATCH' if not miss and ok == len(T) else 'MISMATCH')
