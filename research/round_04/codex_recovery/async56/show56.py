import json, sys
from collections import defaultdict
from statistics import median
T = defaultdict(lambda: defaultdict(int)); S = defaultdict(list)
for p in sys.argv[1:]:
    for l in open(p):
        r = json.loads(l)
        if 'ms' in r: S[r['cond']].append(r); continue
        for k, v in r.items():
            if isinstance(v, int): T[r['cond'], r['method']][k] += v
for (c, m), t in T.items(): print(f"{c:14}{m:20} writes {t['n']} commit {100*t['commit']/t['n']:.1f}% wrong {t['wrong']} (cases {t['case_wrong']}/{t['cases']}) harm {t['harm']}; must change {t['need']}: repaired {100*t['fixed']/max(1,t['need']):.1f}%, left bad silently {t['left_bad_silently']}")
for c, R in S.items():
    out = []
    for k in ('ours', 'no_merge', 'via54', 'exhaustive'):
        v = [x for r in R for x in r['ms'].get(k, [])]; ok = sorted(x for x in v if x is not None)
        if v: out.append(f"{k} {median(ok) if ok else '-'} ms max {ok[-1] if ok else '-'} over cap {len(v)-len(ok)}/{len(v)}")
    m = lambda k: median([x for r in R for x in r[k]] or [0]); print(f"{c:18}", '; '.join(out), f"| clauses {m('clauses'):.0f} vs {m('clauses_no_merge'):.0f} | disagree {sum(r['disagree'] for r in R)} | peak RSS {max(r['rss_mb'] for r in R)} MB")
