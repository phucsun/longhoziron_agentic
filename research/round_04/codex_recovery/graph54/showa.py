import json, sys
from collections import defaultdict
T = defaultdict(lambda: defaultdict(int))
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l)
        for k, v in r.items():
            if isinstance(v, int): T[r['cond'], r['method']][k] += v
for (c, m), t in T.items(): print(f"{c:11}{m:12} commit {t['commit']}/{t['coords']} ({100*t['commit']/t['coords']:.1f}%) wrong {t['wrong']} in {t['case_wrong']}/{t['cases']} cases, complete {t['full']}, runs {t['runs']} ({t['runs']/t['cases']:.2f}/case)")
