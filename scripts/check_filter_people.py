"""What the English filter removes from human comments."""
import json, sys
from count import clean, words
from eng import english_words, CORE
a = b = ea = eb = 0
lost = []
for y in sys.argv[1:]:
    for x in json.load(open(f'hn/train_{y}.json')):
        p = words(clean(x[3], 'html'))
        q = english_words(x[3], 'html')
        a += len(p)
        b += len(q)
        i = [w for w in p if w in CORE]
        j = [w for w in q if w in CORE]
        ea += len(i)
        eb += len(j)
        if len(i) != len(j):
            lost += [w for w in i if w not in j]
print('HN', sys.argv[1:], 'words', a, b, 'errors', ea, eb, 'lost', lost[:12])
