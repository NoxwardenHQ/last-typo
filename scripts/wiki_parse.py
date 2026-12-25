"""Module: split a talk page into signed, dated comments and turn wiki markup into plain lines.
Run as a script it shows the result for a made-up page."""
import re, datetime as D
M = {m: i + 1 for i, m in enumerate('January February March April May June July August September October November December'.split())}
STAMP = re.compile('(\\d\\d):(\\d\\d), (\\d{1,2}) (' + '|'.join(M) + ') (20\\d\\d) \\(UTC\\)')
USER = re.compile('\\[\\[\\s*:?\\s*(?:User(?:[ _]talk)?\\s*:|Special\\s*:\\s*Contributions/)\\s*([^\\]|/#]+)', re.I)
CMT = re.compile('<!--.*?-->', re.S)
BLOCK = re.compile('<(ref|pre|nowiki|syntaxhighlight|source|code|math|blockquote|gallery|q)\\b[^>/]*>.*?</\\1\\s*>|<ref[^>]*/>', re.S | re.I)
FILE = re.compile('\\[\\[\\s*(?:File|Image|Category)\\s*:[^\\[\\]]*(?:\\[\\[[^\\]]*\\]\\][^\\[\\]]*)*\\]\\]', re.I)
LINK = re.compile('\\[\\[([^\\]|]*\\|)?([^\\]]*)\\]\\]')
EXT = re.compile('\\[(?:https?:)?//[^\\s\\]]+\\s*([^\\]]*)\\]')
TAG = re.compile('<[^>\\n]+>')
INNER = re.compile('\\{\\{[^{}]*\\}\\}', re.S)
TABLE = re.compile('^\\{\\|.*?^\\|\\}', re.S | re.M)
HEAD = re.compile('^=+[^\\n]*?=+[ \\t]*$', re.M)
UNS = re.compile('(preceding\\s+)?\\W?unsigned\\W?\\s+comment\\s+(was\\s+)?added\\s+by|comment added by', re.I)

def plain(t):
    t = EXT.sub(' ', t)
    t = LINK.sub(lambda m: m.group(2), t)
    t = TAG.sub('', t)
    t = t.replace("'''''", '').replace("'''", '').replace("''", '')
    t = t.replace('&nbsp;', ' ').replace('&mdash;', '—').replace('&ndash;', '–')
    o = []
    for l in t.split('\n'):
        l = re.sub('^[\\s:*#;]+', '', l)
        l = re.sub('^=+\\s*(.*?)\\s*=+\\s*$', '\\1', l)
        if l and l[0] not in '|!{}':
            o.append(l)
    return '\n'.join(o)

def comments(t):
    t = CMT.sub('', t)
    t = BLOCK.sub(' ', t)
    t = TABLE.sub(' ', t)
    t = FILE.sub(' ', t)
    for _ in range(8):
        n = INNER.sub(lambda m: ' ' + ' '.join((x.group(0) for x in STAMP.finditer(m.group(0)))) + ' ' if STAMP.search(m.group(0)) else ' ', t)
        if n == t:
            break
        t = n
    o = []
    a = 0
    for m in STAMP.finditer(t):
        seg = t[a:m.start()]
        a = m.end()
        H = list(HEAD.finditer(seg))
        seg = seg[H[-1].start():] if H else seg
        tail = seg[-700:]
        U = list(USER.finditer(tail))
        if not U:
            continue
        name = U[-1].group(1).strip().replace('_', ' ')
        cut = len(seg) - len(tail) + U[-1].start()
        for u in reversed(U[:-1]):
            if u.group(1).strip().replace('_', ' ').lower() == name.lower():
                cut = len(seg) - len(tail) + u.start()
            else:
                break
        body = UNS.sub(' ', plain(seg[:cut]))
        ts = D.datetime(int(m[5]), M[m[4]], min(int(m[3]), 28), int(m[1]) % 24, int(m[2]) % 60, tzinfo=D.UTC)
        o.append((ts, name, body))
    return o
if __name__ == '__main__':
    T = '{{Talk header}}\nSome page text above that nobody signed.\n== Wrong date ==\nI beleive the \'\'\'date\'\'\' in [[Rome|the article]] is wrong, see [http://x.org source] and {{tq|teh quoted text}}. <ref>refference</ref> [[User:Ann Lee|Ann]] ([[User talk:Ann Lee|talk]]) 10:05, 3 March 2018 (UTC)\n:No, [[User:Ann Lee]] it is fine.\n:Second line here. — [[Special:Contributions/1.2.3.4|1.2.3.4]] ([[User talk:1.2.3.4|talk]]) 11:00, 4 March 2019 (UTC)\n::Thanks <small>—Preceding [[Wikipedia:Signatures|unsigned]] comment added by [[User:Bob|Bob]] ([[User talk:Bob|talk]] • [[Special:Contributions/Bob|contribs]]) 09:00, 5 May 2020 (UTC)</small>\n== Next ==\nHello there {{ping|Bob}} [[User:Cy|<span style="color:red">Cy</span>]] 12:00, 31 December 2026 (UTC)\n'
    for x in comments(T):
        print(x[0].date(), repr(x[1]), repr(x[2]))
