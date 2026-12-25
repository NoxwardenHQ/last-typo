"""Collect the Hacker News training comments. The only collector that stores text and author names; delete its files after use.
Arguments: tag seed requests years..."""
import json, random, subprocess, sys, time, datetime as D
tag, seed, n = (sys.argv[1], int(sys.argv[2]), int(sys.argv[3]))
years = [int(y) for y in sys.argv[4:]]
R = random.Random(seed)
t0 = time.time()
for y in years:
    out = []
    seen = set()
    for _ in range(n):
        if time.time() - t0 > 52:
            print('time limit at', y)
            break
        a = int(D.datetime(y, 1, 2, tzinfo=D.timezone.utc).timestamp())
        b = int(D.datetime(y, 12, 20, tzinfo=D.timezone.utc).timestamp())
        t = R.randint(a, b)
        u = f'https://hn.algolia.com/api/v1/search_by_date?tags=comment&hitsPerPage=1000&numericFilters=created_at_i%3C{t}&attributesToRetrieve=comment_text,author,created_at_i,objectID&attributesToHighlight='
        o = subprocess.run(['curl', '-sg', '-m', '25', '-A', 'misspelling-research/1.0', u], capture_output=True, text=True).stdout
        try:
            H = json.loads(o)['hits']
        except Exception:
            print('bad', y)
            continue
        for h in H:
            if h.get('comment_text') and h['objectID'] not in seen:
                seen.add(h['objectID'])
                out.append([h['objectID'], h['created_at_i'], h.get('author'), h['comment_text']])
        time.sleep(0.3)
    json.dump(out, open(f'hn/{tag}_{y}.json', 'w'))
    print(y, len(out), flush=True)
