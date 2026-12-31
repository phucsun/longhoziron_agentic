"""POST HOC on the already scored confirmation cases (offline core; live agreement is reported by power.py)."""
import json, sys, glob
from collections import Counter
sys.argv = ['posthoc.py', '5305302', '1']
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    keep = open('posthoc.json').read(); import posthoc; open('posthoc.json', 'w').write(keep)
from env53 import *; from bridge import METHODS
C = json.load(open('confirm_cases.json')); live = {(r['case'], r['method']): r for fn in glob.glob('../../../../.pilot53/confirm/c.[0-9]*.jsonl') for r in map(json.loads, open(fn))}
d = [(c['case'], m, live[c['case'], m]['pre']) for c in C for m in METHODS if any(simulate(c, METHODS[m])[k] != live[c['case'], m][k] for k in ('success', 'exact', 'harm', 'abstain', 'reads'))]
print('live != offline:', d)
for g8 in (LOCKED, SECONDARY):
    q = [c for c in C if c['group'] in g8]; r = [simulate(c, posthoc.test_reading) for c in q]
    print(g8[0], 'post_test_reading success', sum(x['success'] for x in r), 'wrong', sum(not x['abstain'] and not x['exact'] for x in r), 'abstain', sum(x['abstain'] for x in r), 'reads', sum(x['reads'] for x in r), '| cases where outcome differs from live unified', Counter(c['group'] for c, x in zip(q, r) if (x['success'], x['abstain']) != (live[c['case'], 'unified']['success'], live[c['case'], 'unified']['abstain'])))
