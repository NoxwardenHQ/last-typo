"""Pick 120 training comments with at least one misspelling for the editing test."""
import sys, json, random
from count import clean
from eng_lines import english_lines
R = random.Random(424)
C = []
A = set()
for y in range(2016, 2022):
    for x in json.load(open(f'hn/train_{y}.json')):
        t = '\n'.join((l.strip() for l in clean(x[3], 'html').split('\n') if l.strip()))
        L = english_lines(t, 'txt')
        n = sum((l[1] for l in L))
        e = sum((len(l[2]) for l in L))
        if e and 25 <= n <= 130 and ('###' not in t):
            C.append((x[2], t, n, e))
R.shuffle(C)
o = []
for a, t, n, e in C:
    if a not in A:
        A.add(a)
        o.append(t)
    if len(o) == 120:
        break
open('edit/in.txt', 'w').write('\n\n'.join((f'### {i + 1:03d}\n{t}' for i, t in enumerate(o))) + '\n')
L = [l for t in o for l in english_lines(t, 'txt')]
print('candidates', len(C), 'picked', len(o), 'words', sum((l[1] for l in L)), 'errors', sum((len(l[2]) for l in L)))
