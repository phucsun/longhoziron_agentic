"""POST HOC (Codex round 4): is the speed from propagation or from elimination? Same instances as the locked scale grids.
  ve57          : propagation + elimination (SAT if over budget)
  prop+sat      : propagation, then every uncertain component to incremental SAT (budget 0)
  prop_only     : propagation alone (sound, may abstain more)
  sat56         : #0056 SAT on the whole log. Order of calls rotated per instance."""
import sys, os, json, time, random, statistics as st
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async56'))
import gen57, ve57, solve56, exp57
seed, grid = sys.argv[1], sys.argv[2]
for c, kw in exp57.GRIDS[grid]:
    R = random.Random(f'{seed}/{c}'); T = {k: [] for k in ('ve57', 'prop+sat', 'prop_only', 'sat56')}; lost = 0; dis = 0
    for i in range(6):
        I, t = gen57.generate(R, **kw); res = {}
        fns = dict(ve57=lambda: ve57.certify(I), **{'prop+sat': lambda: ve57.certify(I, budget=0)}, prop_only=lambda: (lambda M: {v: (next(iter(x)) if len(x) == 1 else None) for v, x in ve57.propagate(M).items()} if all(M['TH'].values()) else None)(ve57.build(I)), sat56=lambda: solve56.certify(I)[0])
        ks = list(fns); ks = ks[i % 4:] + ks[:i % 4]
        for k in ks: t0 = time.perf_counter(); res[k] = fns[k](); T[k].append(1e3*(time.perf_counter()-t0))
        dis += res['ve57'] != res['prop+sat'] or res['ve57'] != res['sat56']
        if res['prop_only'] is not None: lost += sum(res['ve57'][v] is not None and res['prop_only'][v] is None for v in res['ve57'])
    print(json.dumps(dict(cond=c, med={k: round(st.median(v), 2) for k, v in T.items()}, decisions_lost_without_elimination=lost, disagree=dis)), flush=True)
