"""Count one or more slices. Stores counts and hashes, never the text. Arguments: slice numbers"""
import sys, json, hashlib, re
from wiki_pages import pages
from wiki_parse import comments
from eng_lines import english_lines
IP = re.compile('^(\\d{1,3}(\\.\\d{1,3}){3}|[0-9a-f]{0,4}(:[0-9a-f]{0,4}){3,7}|~?20\\d\\d-\\d+(-\\d+)*)$', re.I)
BOT = re.compile('bot\\b|bot$|message delivery', re.I)
for k in map(int, sys.argv[1:]):
    o = []
    skip = 0
    for ns, ti, tx in pages(f'dl/wiki/s{k:02d}.part'):
        if ns not in (1, 3, 4, 5):
            continue
        h = hashlib.sha256(ti.encode()).hexdigest()[:10]
        for ts, u, b in comments(tx):
            if not 2016 <= ts.year <= 2026:
                continue
            if BOT.search(u):
                skip += 1
                continue
            L = english_lines(b, 'txt')
            if L:
                o.append([h, int(ts.timestamp()), hashlib.sha256(('w' + u).encode()).hexdigest()[:12], int(bool(IP.match(u))), L, ns])
    json.dump(o, open(f'wiki/c{k:02d}.json', 'w'))
    print(k, 'comments', len(o), 'bots skipped', skip, 'blocks, bad', pages.info, flush=True)
