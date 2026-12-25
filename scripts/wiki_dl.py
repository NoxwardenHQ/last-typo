"""Fetch 71 random 10 MB slices of the official Wikipedia export. Set CONTACT to your own address first:
Wikimedia asks automated clients to say who they are. Arguments: part number-of-parts"""
import sys, json, random, time, urllib.request, urllib.error, hashlib, os, re
B = 'https://dumps.wikimedia.org/other/mediawiki_content_current/enwiki/2026-12-01/xml/bzip2/'
UA = {'User-Agent': os.environ['CONTACT']}
N = 10000000
K = 71
F = [(l.split()[0], int(l.split()[-1])) for l in open('lists/wiki_files.txt')]
F.sort(key=lambda x: int(re.search('-p(\\d+)p', x[0])[1]))
T = sum((s for _, s in F))

def place(k):
    x = int((k + random.Random(20261224 * 100 + k).random()) * T / K)
    for n, s in F:
        if x < s:
            return (n, s, min(x, max(0, s - N)))
        x -= s

def fetch(k):
    f = f'dl/wiki/s{k:02d}.part'
    n, s, a = place(k)
    b = min(s, a + N)
    if not (os.path.exists(f) and os.path.getsize(f) == b - a):
        for t in range(4):
            try:
                r = urllib.request.urlopen(urllib.request.Request(B + n, headers={**UA, 'Range': f'bytes={a}-{b - 1}'}), timeout=90)
                if r.status != 206:
                    raise SystemExit(f'server sent the whole file, stopping: {r.status}')
                d = r.read()
                break
            except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                w = int(getattr(e, 'headers', None) and e.headers.get('Retry-After') or 10 * (t + 1))
                print(k, 'retry in', w, e, flush=True)
                time.sleep(w)
        else:
            raise SystemExit(f'slice {k} failed')
        assert len(d) == b - a
        open(f, 'wb').write(d)
    d = open(f, 'rb').read()
    return dict(k=k, name=n, start=a, bytes=len(d), sha256=hashlib.sha256(d).hexdigest())
if __name__ == '__main__':
    j, m = map(int, sys.argv[1:3])
    o = []
    for k in range(j, K, m):
        o.append(fetch(k))
        json.dump(o, open(f'dl/wiki/log_{j}.json', 'w'))
        time.sleep(1)
    print('slices', len(o), 'MB', sum((x['bytes'] for x in o)) / 1000000.0)
