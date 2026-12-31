"""exp57.py scale SEED N GRID | decide SEED N. Truth is never read by a solver. Each solver call is capped (CAP s); a capped call is reported as None."""
import sys, os, json, time, random, signal, resource, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async56'))
from collections import defaultdict
import gen57, ve57, solve56; from oracle_codex import oracle
CAP = 20
class Cap(Exception): pass
def timed(fn):
    def h(*a): raise Cap()
    signal.signal(signal.SIGALRM, h); signal.alarm(CAP); t0 = time.perf_counter()
    try: r = fn(); return r, time.perf_counter()-t0
    except (Cap, OverflowError): return None, None
    finally: signal.alarm(0)
def bounds(I):
    """T4: two-pass min/max; valid only for monotone mechanisms with known theta."""
    M = ve57.build(I); lo, hi = {}, {}; out = {}
    for v in M['order']:
        L = M['lat'][v]; m = L['mech']; t = I['thetas'][m][0]; kd = I['kinds'][m]; a, b = [], []
        for combo in itertools.product(*M['C'][v]):
            if gen57.f(kd, t, tuple(c[0] for c in combo)) != L['y']: continue
            g = lambda B, agg: tuple(c[1][1] if c[1][0] == 'c' else B[c[1][1]] if c[1][0] == 'n' else agg(ve57.levset(M, c[1], I['thetas'][M['lev'][c[1][1]]['mech']][0])) for c in combo)
            a.append(gen57.f(kd, t, g(lo, min))); b.append(gen57.f(kd, t, g(hi, max)))
        lo[v], hi[v] = min(a), max(b); out[v] = lo[v] if lo[v] == hi[v] else None
    return out
GRIDS = {
 'horizon': [(f'n{n}', dict(nlat=n, T=4*n+20, nmech=4)) for n in (10, 40, 160, 640)],
 'delay': [(f'd{d}', dict(delta=d, nlat=30, T=140)) for d in (1, 4, 16, 64)],
 'mechs': [(f'm{m}', dict(nmech=m, nlat=60, T=260)) for m in (1, 4, 8)],
 'overlap': [(f'pool{k}', dict(lpool=k, nlat=60, T=260, nlev=2)) for k in (1, 3, 8, 32)],
 'monotone': [(f'mono_pool{k}', dict(lpool=k, nlat=200, T=820, known=True, kinds=['affine', 'step', 'max'])) for k in (3, 32)],
 'levels': [(f'lev{k}', dict(nlev=k, Lam=20, nlat=60, T=260)) for k in (0, 4, 8)],
}
def scale(seed, N, grid):
    for c, kw in GRIDS[grid]:
        R = random.Random(f'{seed}/{c}'); rec = defaultdict(list); st = defaultdict(list); bad = 0
        for i in range(N):
            I, t = gen57.generate(R, **kw); S = {}
            a, ta = timed(lambda: ve57.certify(I, stats=S)); rec['ve57'].append(ta)
            for k in ('residual', 've_calls', 'max_width', 'certified_by_propagation'): st[k].append(S.get(k))
            b, tb = timed(lambda: solve56.certify(I)[0]); rec['sat56_merged'].append(tb); bad += a is not None and b is not None and a != b
            if kw.get('nlat', 10) <= 160 and kw.get('delta', 3) <= 16: d_, td = timed(lambda: solve56.certify(I, collapse=False)[0]); rec['sat_direct'].append(td); bad += a is not None and d_ is not None and a != d_
            if kw.get('known'): m_, tm = timed(lambda: bounds(I)); rec['bounds'].append(tm); bad += a is not None and m_ is not None and a != m_
            if i < 2 and kw.get('nlat', 10) <= 30: o, to = timed(lambda: oracle(I, cap=2000000)); rec['exhaustive'].append(to); bad += a is not None and o is not None and any((a[v] is not None) != (len(o[v]) == 1) for v in a)
            st['latches'].append(len(I['latches'])); st['sat_fallback'].append(S.get('sat_fallback', 0))
            if grid in ('horizon', 'overlap'): e, te = timed(lambda: ve57.certify(I, budget=10**30)); rec['ve_only'].append(te); bad += a is not None and e is not None and a != e
        print(json.dumps(dict(grid=grid, cond=c, seed=seed, n=N, ms={k: [None if x is None else round(1e3*x, 2) for x in v] for k, v in rec.items()}, stats=st, disagree=bad, rss_mb=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss//1024)), flush=True)
def hard(seed, N):
    """T2 family: random 3-CNF at clause ratio 4.26 through the delta=1 gadget. Both solvers are exponential in the worst case."""
    import theory57x as T
    for n in (4, 6, 8, 10, 12):
        R = random.Random(f'{seed}/hard{n}'); rec = defaultdict(list); W = []
        for _ in range(N):
            phi = [[R.choice([1, -1])*v for v in R.sample(range(1, n+1), 3)] for _ in range(round(4.26*n))]; I, w = T.gadget(n, phi); S = {}
            a, ta = timed(lambda: ve57.certify(I, stats=S)); rec['ve57'].append(ta); W.append((S.get('max_width'), S.get('sat_fallback', 0)))
            a2, t2 = timed(lambda: ve57.certify(I, budget=10**30)); rec['ve_only'].append(t2)
            b, tb = timed(lambda: solve56.certify(I)[0]); rec['sat56_merged'].append(tb)
        print(json.dumps(dict(grid='hard', cond=f'vars{n}', seed=seed, n=N, ms={k: [None if x is None else round(1e3*x, 2) for x in v] for k, v in rec.items()}, width=W)), flush=True)
if __name__ == '__main__':
    g = sys.argv[1]
    if g == 'scale': scale(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    elif g == 'hard': hard(sys.argv[2], int(sys.argv[3]))
def decide(seed, N):
    """Decision equivalence with the #0056 SAT method on every #0056 condition, plus accuracy against the simulated truth."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async56'))
    import exp56
    for c, kw in exp56.C.items():
        R = random.Random(f'{seed}/{c}'); q = defaultdict(int); tr = c == 'triggered'
        for _ in range(N):
            I, t = gen57.generate(R, **kw); Y = {l['var']: l['y'] for l in I['latches']}; S = {}
            a = ve57.certify(I, trig=tr, stats=S); b = solve56.certify(I, trig=tr)[0]
            q['cases'] += 1; q['n'] += len(Y); q['differs_from_sat56'] += sum(a[v] != b[v] for v in Y); q['commit'] += sum(a[v] is not None for v in Y)
            q['wrong'] += sum(a[v] is not None and a[v] != t['cf'][v] for v in Y); need = [v for v in Y if Y[v] != t['cf'][v]]; q['need'] += len(need); q['fixed'] += sum(a[v] == t['cf'][v] for v in need)
            q['by_propagation'] += S.get('certified_by_propagation', 0); q['residual'] += S.get('residual', 0); q['sat_fallback'] += S.get('sat_fallback', 0); q['no_world'] += not S
        print(json.dumps(dict(cond=c, seed=seed, **q)), flush=True)
if __name__ == '__main__' and sys.argv[1] == 'decide': decide(sys.argv[2], int(sys.argv[3]))
