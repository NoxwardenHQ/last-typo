"""Module: ask GitHub, through its command-line tool, for the 100 issues opened after a given moment."""
import json, subprocess, time
Q = 'query($q:String!){rateLimit{cost remaining resetAt} search(query:$q,type:ISSUE,first:100){issueCount nodes{... on Issue{databaseId createdAt title body author{__typename login ... on User{createdAt}}}}}}'

def get(t0, t1):
    q = f'is:issue created:{t0:%Y-%m-%dT%H:%M:%SZ}..{t1:%Y-%m-%dT%H:%M:%SZ} sort:created-asc'
    o = subprocess.run(['gh', 'api', 'graphql', '-f', 'query=' + Q, '-f', 'q=' + q], capture_output=True, text=True, timeout=60)
    j = json.loads(o.stdout)
    if 'data' not in j or not j['data'] or (not j['data'].get('search')):
        raise RuntimeError((o.stderr or json.dumps(j))[:300])
    return j['data']
