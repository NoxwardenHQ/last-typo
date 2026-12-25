"""Collect GitHub issues. Stores counts and hashes, never the text. Arguments: words years..."""
import json, random, sys, time, hashlib, subprocess, datetime as D
from gh_get import get
from eng_lines import english_lines
WANT = int(sys.argv[1])
iso = lambda s: D.datetime.fromisoformat(s.replace('Z', '+00:00')).replace(tzinfo=None)
for y in map(int, sys.argv[2:]):
    R = random.Random(5000 + y)
    seen = set()
    out = []
    tot = err = req = skip = run = 0
    t0 = time.time()
    lo = D.datetime(y, 1, 2)
    span = int((D.datetime(y, 12, 20) - lo).total_seconds())
    while tot < WANT and run < 6:
        t = lo + D.timedelta(seconds=R.randint(0, span))
        req += 1
        try:
            d = get(t, t + D.timedelta(minutes=20))
            run = 0
        except Exception as e:
            err += 1
            run += 1
            print(y, 'error', str(e)[:160], flush=True)
            time.sleep(60)
            continue
        for n in d['search']['nodes']:
            if not n or n['databaseId'] in seen:
                continue
            seen.add(n['databaseId'])
            a = n['author'] or {}
            if a.get('__typename') != 'User' or a['login'].lower().endswith(('[bot]', '-bot', '_bot')):
                skip += 1
                continue
            L = english_lines((n['title'] or '') + '\n\n' + (n['body'] or ''), 'md')
            if L:
                c = iso(n['createdAt'])
                out.append([n['databaseId'], int(c.timestamp()), hashlib.sha256(('g' + a['login']).encode()).hexdigest()[:12], (c - iso(a['createdAt'])).days, L])
                tot += sum((x[1] for x in L))
        if req % 60 == 0:
            json.dump(out, open(f'gh/main_{y}.json', 'w'))
        if d['rateLimit']['remaining'] < 150:
            w = (iso(d['rateLimit']['resetAt']) - D.datetime.now(D.UTC).replace(tzinfo=None)).total_seconds() + 5
            print('waiting for the hourly limit %.0f s' % w, flush=True)
            time.sleep(max(5, w))
        time.sleep(0.3)
    json.dump(out, open(f'gh/main_{y}.json', 'w'))
    print(y, 'issues', len(out), 'bots or deleted', skip, 'words', tot, 'errors', sum((len(x[2]) for i in out for x in i[4])), 'requests', req, 'failed', err, 'min %.1f' % ((time.time() - t0) / 60), flush=True)
