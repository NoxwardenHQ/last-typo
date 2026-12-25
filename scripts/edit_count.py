"""Count what is left after a chatbot has corrected those comments. The comments and the edits are not published."""
import sys, re, os, difflib, collections
from eng_lines import english_lines
from count import words

def load(f):
    p = re.split('(?m)^### (\\d{3})[ \\t]*$', open(f).read())
    return {p[i]: p[i + 1].strip() for i in range(1, len(p) - 1, 2)}
E = lambda t: [w for l in english_lines(t, 'txt') for w in l[2]]
S = load('edit/in.txt')
tot = sum((len(E(t)) for t in S.values()))
print('before: texts', len(S), 'errors', tot)
for k in ('fix', 'polish'):
    for m in ('haiku', 'sonnet', 'opus'):
        f = f'edit/{m}_{k}.txt'
        if not os.path.exists(f):
            print(m, k, 'not ready')
            continue
        O = load(f)
        left = new = n0 = n1 = same = ident = 0
        W = []
        for i, t in S.items():
            u = O.get(i, '')
            a, b = (collections.Counter(E(t)), collections.Counter(E(u)))
            left += sum((a & b).values())
            new += sum((b - a).values())
            W += (a & b).elements()
            x, y = (words(t), words(u))
            n0 += len(x)
            n1 += len(y)
            same += sum((z.size for z in difflib.SequenceMatcher(None, x, y, False).get_matching_blocks()))
            ident += x == y
        print(m, k, 'texts', len(set(O) & set(S)), 'errors left', left, 'of', tot, '= %.0f%%' % (100 * left / tot), 'new', new, '| human words kept %.0f%%' % (100 * same / n0), 'words', n0, '->', n1, 'untouched texts', ident, 'left:', collections.Counter(W).most_common(6))
