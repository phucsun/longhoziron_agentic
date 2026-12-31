"""#0061 controlled experiments (protocol PROTOCOL61.md). E1: MINLOG (IHS vs ENUM vs GREEDY). E2: multi-query IDENTIFY-all
(SCR shared relaxation vs incremental SAT). Per-method cap via SIGALRM."""
import itertools, random, sys, os, time, signal, json
from collections import Counter
H = os.path.dirname(os.path.abspath(__file__))
for d in ('async58', 'async59', 'async60'): sys.path.insert(0, os.path.join(H, '..', d))
from pysat.solvers import Cadical153
from dich58 import rand_circuit, FAM, karr, bounds
from hid58 import intervene, run
from obs60 import encode, safe_lit, ihs
from act60 import scr, prep, relax
CAP = 20
class TO(Exception): pass
def _alarm(*a): raise TO()
signal.signal(signal.SIGALRM, _alarm)
def timed(f, *a):
    signal.alarm(CAP); t = time.time()
    try: r = f(*a); ok = True
    except TO: r, ok = None, False
    finally: signal.alarm(0)
    return r, ok, time.time() - t
def pair_solver(C, Cp, obs, req, cand):
    n = len(C); nxt = [4 * n]; c1, Y1, Z1 = encode(C, Cp, obs, 0, nxt); c2, Y2, Z2 = encode(C, Cp, obs, 2 * n, nxt)
    cl = c1 + c2; safe_lit(req, Z1, nxt, cl, True); safe_lit(req, Z2, nxt, cl, False); eq = {}
    for h in cand:
        e = nxt[0] = nxt[0] + 1; eq[h] = e; cl += [[-e, -Y1(h), Y2(h)], [-e, Y1(h), -Y2(h)]]
    return Cadical153(bootstrap_with=cl), eq, Y1, Y2
def enum(C, Cp, obs, req, cand):
    s, eq, *_ = pair_solver(C, Cp, obs, req, cand)
    try:
        for k in range(len(cand) + 1):
            for S in itertools.combinations(cand, k):
                if not s.solve(assumptions=[eq[h] for h in S]): return set(S)
        return None
    finally: s.delete()
def greedy(C, Cp, obs, req, cand):
    s, eq, Y1, Y2 = pair_solver(C, Cp, obs, req, cand); S = []; cnt = Counter()
    try:
        while s.solve(assumptions=[eq[h] for h in S]):
            m = set(l for l in s.get_model() if l > 0); D = [h for h in cand if (Y1(h) in m) != (Y2(h) in m)]
            if not D: return None
            for h in D: cnt[h] += 1
            S.append(max(D, key=lambda h: (cnt[h], -h)))
        return set(S)
    finally: s.delete()
def gen(R, n, po):
    fam = R.choice(['affine', 'monotone', 'andor_xor']); C = rand_circuit(R, n, FAM[fam], alts=(1, 3), dup=.3); Cp = intervene(R, C)
    y = run(C, [R.randrange(len(a)) for a in C]); obs = {j: y[j] for j in range(n) if R.random() < po}
    return fam, C, Cp, obs
def has_world(C, Cp, obs):
    n = len(C); nxt = [2 * n]; cl, Y, Z = encode(C, Cp, obs, 0, nxt); s = Cadical153(bootstrap_with=cl); r = s.solve(); s.delete(); return r
def e1(seed, N, n):
    R = random.Random(f'E1-61-{seed}-{n}'); out = []
    while len(out) < N:
        fam, C, Cp, obs = gen(R, n, .4)
        if not has_world(C, Cp, obs): continue
        cand = [j for j in range(n) if j not in obs]; yc = run(Cp, [R.randrange(len(a)) for a in C])
        req = {t: {yc[t]} for t in R.sample(range(n), 2)}
        rec = dict(seed=seed, n=n, fam=fam, ncand=len(cand))
        for nm, f in (('ihs', lambda *a: ihs(*a)[0]), ('enum', enum), ('greedy', greedy)):
            r, ok, dt = timed(f, C, Cp, obs, req, cand); rec[nm] = None if not ok else (-1 if r is None else len(r)); rec[nm + '_t'] = dt; rec[nm + '_done'] = ok
        out.append(rec)
    return out
def identify_sat(C, Cp, obs):
    n = len(C); nxt = [2 * n]; cl, Y, Z = encode(C, Cp, obs, 0, nxt); s = Cadical153(bootstrap_with=cl); res = []
    for t in range(n):
        res.append(frozenset(v for v in (0, 1) if s.solve(assumptions=[Z(t) if v else -Z(t)])))
    s.delete(); return res
def identify_scr(C, Cp, obs, inner):
    Hc, F, Z = prep(C, obs); r = relax(C, Cp, obs, Hc, F, {}, inner); res = []
    S0 = r[0]
    for t in range(len(C)):
        if len(S0[t]) == 1: res.append(frozenset(S0[t])); continue
        vals = set()
        for v in (0, 1):                     # v possible  <=>  not VERIFY(t = 1-v)
            ok = scr(C, Cp, obs, {t: {1 - v}}, inner)[0]
            if not ok: vals.add(v)
        res.append(frozenset(vals))
    return res
def e2(seed, N, n):
    R = random.Random(f'E2-61-{seed}-{n}'); out = []
    while len(out) < N:
        fam, C, Cp, obs = gen(R, n, R.choice([.3, .5]))
        if fam == 'andor_xor' or not has_world(C, Cp, obs): continue
        inner = karr if fam == 'affine' else bounds
        a, oka, ta = timed(identify_sat, C, Cp, obs); b, okb, tb = timed(identify_scr, C, Cp, obs, inner)
        out.append(dict(seed=seed, n=n, fam=fam, sat_t=ta, scr_t=tb, sat_done=oka, scr_done=okb,
                        agree=(a == b) if (oka and okb) else None, identified=sum(len(x) == 1 for x in a) if oka else None))
    return out
if __name__ == '__main__':
    exp, seed, N, n = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    for r in (e1 if exp == 'E1' else e2)(seed, N, n): print(json.dumps(r), flush=True)
