"""Turn Wikipedia's list into lists/pairs.json, with a reason for every entry left out, and work out how much text is needed."""
import json
D = set((w.strip().lower() for w in open('/usr/share/dict/words')))
AMB = {'thru': 'informal variant', 'moreso': 'variant', 'afair': 'abbreviation', 'lsat': 'exam', 'gya': 'unit', 'ther': 'fragment', 'ect': 'therapy or etc', 'inbetween': 'variant', 'scaleable': 'variant', 'unuseable': 'variant', 'holliday': 'surname', 'ninties': 'maps to 1990s', 'referer': 'HTTP header', 'noveau': 'names', 'relected': 'unclear', 'copywrite': 'profession', 'teh': 'often a joke', 'millenial': 'names', 'cannister': 'variant', 'heros': 'names', 'gameboy': 'product'}
core, casual, out = ({}, {}, {})
for l in open('lists/wp.txt'):
    if '->' not in l or l.startswith('<'):
        continue
    a, b = l.strip().split('->', 1)
    a = a.strip().lower()
    b = [x.strip().lower() for x in b.split(',')]
    if not (a.isascii() and a.isalpha()):
        out[a] = 'not a plain word'
    elif a in AMB:
        out[a] = AMB[a]
    elif a in D:
        out[a] = 'in dictionary'
    elif all((' ' in x or "'" in x for x in b)):
        casual[a] = b
    elif len(a) < 4:
        out[a] = 'too short'
    else:
        core[a] = b
json.dump(dict(core=core, casual=casual, out=out), open('lists/pairs.json', 'w'), indent=0)
print('core', len(core), 'casual', len(casual), 'out', len(out))
C = json.load(open('lists/train_counts.json'))
N = sum(C['per'].values())
c = sum((C['C'].get(a, 0) for a in core))
k = sum((C['C'].get(a, 0) for a in casual))
print('train words', N, 'core errors', c, 'per M %.0f' % (1000000.0 * c / N), 'types', sum((1 for a in core if C['C'].get(a))), 'casual', k, 'per M %.0f' % (1000000.0 * k / N))
r = c / N
for pts in (10, 5, 3):
    need = 2 * (1.96 / (pts / 100)) ** 2
    print('+-%d points: errors needed %.0f, words %.1fM per side' % (pts, need, need / r / 1000000.0))
