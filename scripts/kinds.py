"""Sort every misspelling into a kind (letter lost, neighbours swapped and so on). Writes lists/kinds.json."""
import json, collections
CORE = json.load(open('lists/pairs.json'))['core']

def kind(a, b):
    if ' ' in b or "'" in b:
        return 'joined'
    if len(a) == len(b):
        d = [i for i in range(len(a)) if a[i] != b[i]]
        if len(d) == 1:
            return 'letter swapped for another'
        if len(d) == 2 and d[1] == d[0] + 1 and (a[d[0]] == b[d[1]]) and (a[d[1]] == b[d[0]]):
            return 'neighbours swapped'
        return 'other'
    if len(a) + 1 == len(b):
        for i in range(len(b)):
            if b[:i] + b[i + 1:] == a:
                return 'double letter lost' if i and b[i] == b[i - 1] or (i + 1 < len(b) and b[i] == b[i + 1]) else 'letter lost'
    if len(a) == len(b) + 1:
        for i in range(len(a)):
            if a[:i] + a[i + 1:] == b:
                return 'letter doubled' if i and a[i] == a[i - 1] or (i + 1 < len(a) and a[i] == a[i + 1]) else 'letter added'
    return 'other'
K = {a: kind(a, b[0]) for a, b in CORE.items()}
if __name__ == '__main__':
    json.dump(K, open('lists/kinds.json', 'w'))
    print(collections.Counter(K.values()))
    for a in ('recieve', 'seperate', 'occured', 'comming', 'teh', 'adn', 'alot', 'becuase', 'goverment'):
        print(a, CORE.get(a), K.get(a))
