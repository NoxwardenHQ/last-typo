"""Module: strip code, links, quotations and tables, then split what is left into plain prose words."""
import re, html
PRE = re.compile('<pre>.*?</pre>|<code>.*?</code>', re.S | re.I)
A = re.compile('<a [^>]*>.*?</a>', re.S | re.I)
TAG = re.compile('<[^>]+>')
FENCE = re.compile('```.*?(```|\\Z)|~~~.*?(~~~|\\Z)', re.S)
TICK = re.compile('`[^`\\n]*`')
URL = re.compile('(?:https?://|www\\.)\\S+|\\S+@\\S+')
CMT = re.compile('<!--.*?-->', re.S)
TOK = re.compile('[^\\s]+')
STRIP = '"\'“”‘’()[]{}<>.,;:!?*_~…-–—|/\\#'
WORD = re.compile("[A-Za-z]+(?:['’][A-Za-z]+)?\\Z")
SPLIT = re.compile('[/—–]|--|\\.{2,}|(?<=[a-z]),(?=[a-z])|(?<=[A-Za-z])-(?=[A-Za-z])')

def clean(t, kind):
    if kind == 'html':
        t = PRE.sub(' ', t)
        t = A.sub(' ', t)
        t = t.replace('<p>', '\n').replace('</p>', '\n')
        t = html.unescape(TAG.sub('', t))
    if kind == 'md':
        t = CMT.sub(' ', t)
        t = FENCE.sub(' ', t)
        t = TICK.sub(' ', t)
        t = re.sub('^(    |\\t).*$', ' ', t, flags=re.M)
        t = re.sub('!?\\[([^\\]]*)\\]\\([^)]*\\)', '\\1', t)
        t = TAG.sub(' ', t)
    t = URL.sub(' ', t)
    return '\n'.join((l for l in t.split('\n') if not l.lstrip().startswith(('>', '|'))))

def words(t):
    o = []
    for m in TOK.findall(t):
        for p in SPLIT.split(m):
            p = p.strip(STRIP)
            if p and WORD.match(p) and (p[1:].islower() or len(p) == 1 or p.isupper()):
                o.append(p.lower().replace('’', "'"))
    return o
