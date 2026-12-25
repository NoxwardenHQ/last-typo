"""Collect one year of Hacker News. Stores counts, listed misspellings and a hashed author, never the text.
Arguments: year words time-limit-in-seconds"""
import json, random, subprocess, sys, time, hashlib, datetime as D
from eng import english_words, CORE
from count import clean, words
P = json.load(open('lists/pairs.json'))['casual']
y, n, lim = (int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
R = random.Random(1000 + y)
t0 = time.time()
seen = set()
out = []
bad = 0
req = 0
try:
    seen = {x[0] for x in json.load(open(f'hn/train_{y}.json'))}
except FileNotFoundError:
    pass
a = int(D.datetime(y, 1, 2, tzinfo=D.timezone.utc).timestamp())
b = int(D.datetime(y, 12, 20, tzinfo=D.timezone.utc).timestamp())
tot = 0
while tot < n and time.time() - t0 < lim:
    t = R.randint(a, b)
    u = f'https://hn.algolia.com/api/v1/search_by_date?tags=comment&hitsPerPage=1000&numericFilters=created_at_i%3C{t}&attributesToRetrieve=comment_text,author,created_at_i,objectID&attributesToHighlight='
    o = subprocess.run(['curl', '-sg', '-m', '25', '-A', 'misspelling-research/1.0', u], capture_output=True, text=True).stdout
    req += 1
    try:
        H = json.loads(o)['hits']
    except Exception:
        bad += 1
        time.sleep(5)
        continue
    for h in H:
        i = h['objectID']
        if i in seen or not h.get('comment_text') or (not a <= h['created_at_i'] <= b + 86400):
            continue
        seen.add(i)
        w = english_words(h['comment_text'], 'html')
        tot += len(w)
        if w:
            out.append([i, h['created_at_i'], hashlib.sha256(('s' + str(h.get('author'))).encode()).hexdigest()[:12], len(w), [x for x in w if x in CORE], [x for x in w if x in P]])
    time.sleep(0.4)
json.dump(out, open(f'hn/main_{y}.json', 'w'))
print(y, 'comments', len(out), 'words', tot, 'errors', sum((len(x[4]) for x in out)), 'requests', req, 'bad', bad, 'sec %.0f' % (time.time() - t0), flush=True)
