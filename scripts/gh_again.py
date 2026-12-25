"""Exploratory: a fresh sample with a new seed, plus open signs of AI. Arguments: year part"""
import sys, json, random, re, time, datetime as D
from gh_get import get
from eng_lines import english_lines
y = int(sys.argv[1])
R = random.Random(9100 + y + int(sys.argv[2]))
lo = D.datetime(y, 1, 2)
span = int((D.datetime(y, 12, 20) - lo).total_seconds())
o = []
t0 = time.time()
bad = 0
seen = set()
SIG = re.compile('(generated|created|written|filed|opened|authored|drafted|reported)\\s+(with|by|using|via)\\W{0,4}(\\[?claude|copilot|cursor|codex|chatgpt|gpt|gemini|devin|an? ai\\b|ai\\b)|co-authored-by:\\s*(claude|copilot|cursor|codex)|🤖', re.I)
while time.time() - t0 < 46:
    t = lo + D.timedelta(seconds=R.randint(0, span))
    try:
        d = get(t, t + D.timedelta(minutes=20))
    except Exception:
        bad += 1
        continue
    for n in d['search']['nodes']:
        if not n or n['databaseId'] in seen:
            continue
        seen.add(n['databaseId'])
        a = n['author'] or {}
        if a.get('__typename') != 'User' or a['login'].lower().endswith(('[bot]', '-bot', '_bot')):
            continue
        b = n['body'] or ''
        L = english_lines((n['title'] or '') + '\n\n' + b, 'md')
        if L:
            o.append([hash(a['login']), sum((l[1] for l in L)), sum((len(l[2]) for l in L)), bool(SIG.search(b)), b.count('—'), len(re.findall('(?m)^#{1,4} ', b))])
json.dump(o, open(f'gh/again_{y}_{sys.argv[2]}.json', 'w'))
print(y, 'issues', len(o), 'failed', bad)
