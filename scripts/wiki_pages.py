"""Module: take whole pages out of a slice. A damaged block breaks the run, so no page is glued together wrongly."""
import re, html, sys
from wiki_bz import blocks
P = re.compile('<page>(.*?)</page>', re.S)
TX = re.compile('<text[^>]*>(.*?)</text>', re.S)

def pages(f):
    B = blocks(open(f, 'rb').read())
    run = []
    bad = 0

    def out(run):
        t = b''.join(run).decode('utf-8', 'replace')
        for m in P.finditer(t):
            p = m[1]
            x = TX.search(p)
            if x:
                yield (int(re.search('<ns>(\\d+)</ns>', p)[1]), html.unescape(re.search('<title>(.*?)</title>', p)[1]), html.unescape(x[1]))
    for b in B:
        if b is None:
            yield from out(run)
            run = []
            bad += 1
        else:
            run.append(b)
    yield from out(run)
    pages.info = (len(B), bad)
