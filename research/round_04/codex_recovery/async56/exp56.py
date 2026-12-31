"""exp56.py decide SEED N | scale SEED N. Unit = case; latched values (writes) are nested in cases. Truth = a second simulated world, never a solver's model."""
import json, resource, random, sys, time, itertools
from collections import defaultdict
from asim import *; import solve56 as S
from reduce54 import solve54
def assume(I, d):
    """Fixed-delay rule, lenient: every read exactly d slots late; parameters contradicted by the log are dropped only if some remain; unexplained writes are kept."""
    E = S.Enc(I); ok = [list(t) for t in I['thetas']]; L = sorted(I['latches'], key=lambda l: l['slot']); out = {}; exp = set()
    for l in L:
        x = tuple(E.at(r, l['slot']-1-d, False) for r in l['reads']); k = [t for t in ok[l['mech']] if f(I['kinds'][l['mech']], t, x) == l['y']]
        if k: ok[l['mech']] = k; exp.add(l['var'])
    for l in L:
        if l['var'] not in exp: out[l['var']] = l['y']; continue
        x = []; p = l['slot']-1-d
        for r in l['reads']:
            c = E.at(r, p, True)
            if isinstance(c, tuple) and c[0] == 'n': c = out[r]
            elif isinstance(c, tuple): q = E.lev[r]; z = {f(I['kinds'][q['mech']], t, tuple(E.at(a, p, True) for a in q['reads'])) for t in ok[q['mech']]}; c = z.pop() if len(z) == 1 else None
            x.append(c)
        z = {f(I['kinds'][l['mech']], t, tuple(x)) for t in ok[l['mech']]} if None not in x else set(); out[l['var']] = z.pop() if len(z) == 1 else None
    return out
def touched(I, fresh):
    """Keep a write no bad value can have reached within the window; re-run the others now."""
    E = S.Enc(I); dirty = set(); out = {}
    for l in sorted(I['latches'], key=lambda l: l['slot']):
        hit = False
        for r in l['reads']:
            for p in range(l['slot']-1-I['delta'], l['slot']):
                if r in E.src: hit |= E.at(r, p, False) != E.at(r, p, True)
                elif r in E.lat: hit |= r in dirty and p >= E.lat[r]['slot']
                elif r not in E.lev: pass
                else: hit |= any(E.at(a, q, False) != E.at(a, q, True) for a in E.lev[r]['reads'] for q in range(p-I['Lam']-I['delta'], p+1))
        if hit: dirty.add(l['var'])
        out[l['var']] = (fresh[l['var']] if fresh else None) if hit else l['y']
    return out
M = dict(wait_only=lambda I, t: {l['var']: l['y'] for l in I['latches']}, immediate54=lambda I, t: S.certify(I, delta=0, robust=False)[0], immediate_lenient=lambda I, t: assume(I, 0), fixed_lenient=lambda I, t: assume(I, min(1, I['delta'])),
    latest_compatible=lambda I, t: S.latest_compatible(I), rerun_touched=lambda I, t: touched(I, t['fresh']), refuse_touched=lambda I, t: touched(I, None), window_local=lambda I, t: S.certify(I, share=False)[0], ours_fixed_schedule=lambda I, t: S.certify(I, robust=False)[0], ours=lambda I, t: S.certify(I)[0], ours_trigger=lambda I, t: S.certify(I, trig=True)[0])
C = {'known': dict(known=True), 'unknown': dict(), 'nodelay': dict(delta=0), 'delay1': dict(delta=1), 'delay6': dict(delta=6), 'delay12': dict(delta=12), 'quiet_sources': dict(ext=0.05), 'no_levels': dict(nlev=0), 'more_levels': dict(nlev=4, Lam=20), 'bound_broken': dict(delta=1, true_delta=4), 'triggered': dict(triggered=1.)}
def decide(seed, N):
    for c, kw in C.items():
        R = random.Random(f'{seed}/{c}'); T = {m: defaultdict(int) for m in M}
        for _ in range(N):
            I, t = generate(R, **kw); Y = {l['var']: l['y'] for l in I['latches']}
            for m, fn in M.items():
                a = fn(I, t); q = T[m]; q['cases'] += 1; q['n'] += len(Y); w = [v for v in Y if a[v] is not None and a[v] != t['cf'][v]]
                q['commit'] += sum(a[v] is not None for v in Y); q['wrong'] += len(w); q['case_wrong'] += bool(w); q['harm'] += sum(Y[v] == t['cf'][v] for v in w); need = [v for v in Y if Y[v] != t['cf'][v]]; q['need'] += len(need); q['fixed'] += sum(a[v] == t['cf'][v] for v in need); q['left_bad_silently'] += sum(a[v] == Y[v] for v in need)
        for m in M: print(json.dumps(dict(cond=c, method=m, seed=seed, **T[m])), flush=True)
def scale(seed, N):
    from oracle_codex import oracle
    G = [(f'writes{n}', dict(nlat=n, T=4*n+20, nmech=4)) for n in (10, 40, 160, 640)]+[(f'window{d}', dict(delta=d, nlat=20, T=100, ext=.3)) for d in (1, 4, 16, 64)]+[(f'sources{s}', dict(nsrc=s, nlat=40, T=200)) for s in (2, 8, 32)]+[(f'window{d}_nolevel', dict(delta=d, nlat=20, T=100, nlev=0)) for d in (4, 16, 64)]
    for c, kw in G:
        R = random.Random(f'{seed}/{c}'); T = defaultdict(list); cl = []; clr = []; bad = 0
        for i in range(N):
            I, t = generate(R, **kw); t0 = time.perf_counter(); a, E = S.certify(I); T['ours'].append(time.perf_counter()-t0); cl.append(len(E.C))
            if kw.get('delta', 3) <= 16 and kw.get('nlat') <= 160: t0 = time.perf_counter(); b, E = S.certify(I, collapse=False); T['no_merge'].append(time.perf_counter()-t0); clr.append(len(E.C)); bad += a != b
            if kw.get('nlev') == 0: t0 = time.perf_counter(); b = solve54(I); T['via54'].append(time.perf_counter()-t0); bad += a != b
            if i < 2:
                t0 = time.perf_counter()
                try: o = oracle(I, cap=1500000); T['exhaustive'].append(time.perf_counter()-t0); bad += any((a[v] is not None) != (len(o[v]) == 1) for v in a)
                except OverflowError: T['exhaustive'].append(None)
        print(json.dumps(dict(cond=c, seed=seed, n=N, ms={k: [None if x is None else round(1e3*x, 2) for x in v] for k, v in T.items()}, clauses=cl, clauses_no_merge=clr, disagree=bad, rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)), flush=True)
if __name__ == '__main__': globals()[sys.argv[1]](sys.argv[2], int(sys.argv[3]))
