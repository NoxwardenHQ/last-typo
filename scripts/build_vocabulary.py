"""Words seen five times or more in the training comments, for the English filter. Two words that are only user handles were removed by hand."""
import json
CORE = json.load(open('lists/pairs.json'))['core']
C = json.load(open('lists/train_counts.json'))['C']
V = sorted(((w, c) for w, c in C.items() if c >= 5 and w not in CORE), key=lambda x: -x[1])
json.dump(dict(V), open('lists/vocabulary.json', 'w'), indent=0)
