"""Module: keep only English lines. A line of six or more words passes if at least 70% of them are in lists/vocabulary.json;
a shorter line is judged by the whole text. Added after the first machine test failed, see CHANGES.md."""
import json, re, sys
from count import clean, words
_P = json.load(open('lists/pairs.json'))
CORE = _P['core']
V = set(json.load(open('lists/vocabulary.json')))
AL = re.compile("[^\\W\\d_]+(?:['’][^\\W\\d_]+)?")

def share(l):
    t = [w.lower().replace('’', "'") for w in AL.findall(l)]
    return (sum((w in V for w in t)), len(t))

def english_words(t, kind):
    L = [(l, *share(l)) for l in clean(t, kind).split('\n')]
    a = sum((x[1] for x in L))
    n = sum((x[2] for x in L))
    doc = n > 0 and a / n >= 0.7
    o = []
    for l, k, m in L:
        if m and (k / m >= 0.7 if m >= 6 else doc):
            o += words(l)
    return o
