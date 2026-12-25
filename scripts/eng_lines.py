"""Module: the same filter, with lines kept apart so that repeated template lines can be dropped."""
import hashlib
from count import clean, words
from eng import share, CORE

def english_lines(t, kind):
    L = [(l, *share(l)) for l in clean(t, kind).split('\n')]
    a = sum((x[1] for x in L))
    n = sum((x[2] for x in L))
    doc = n > 0 and a / n >= 0.7
    o = []
    for l, k, m in L:
        if m and (k / m >= 0.7 if m >= 6 else doc):
            w = words(l)
            if w:
                o.append([hashlib.sha256(' '.join(w).encode()).hexdigest()[:10], len(w), [x for x in w if x in CORE]])
    return o
