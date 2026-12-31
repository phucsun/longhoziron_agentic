"""Copy of async56/asim.py with two knobs: lpool (how many earlier latches a latch may read; asim uses 3) and kinds (restrict mechanism families).
Asynchronous simulator. Truth is produced by running two worlds under one exogenous schedule; level controllers skip no-op writes, so the
counterfactual log can contain writes the factual log does not, and vice versa. Solvers see only instance()."""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'graph54')); sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'async56'))
from model import FAM, NOMINAL, QUIET, D
def f(k, th, x): return int(FAM[k][1](th, x, QUIET[k]))
def generate(R, T=48, nsrc=4, nlat=10, nlev=2, nmech=4, delta=3, Lam=14, ext=0.3, known=False, true_delta=None, triggered=0., lpool=3, kinds=None):
    """ext: share of free slots with a legitimate source write. true_delta > delta breaks the staleness bound. triggered: latches that fire only if their trigger source changed."""
    td = delta if true_delta is None else true_delta; kinds = [R.choice(kinds or list(FAM)) for _ in range(nmech)]; th = [R.choice(NOMINAL[k]) for k in kinds]
    src0 = [R.randrange(D) for _ in range(nsrc)]; a = R.randrange(nsrc); slots = list(range(1, T+1)); act = {}
    tick = {k: [] for k in range(nlev)}
    for k in range(nlev):                                 # at least one tick in every Lam slots
        t = 0
        while t < T:
            c = [s for s in range(t+1, min(T, t+Lam)+1) if s not in act]
            if not c: break
            t = R.choice(c[len(c)//2:]); act[t] = ('level', k); tick[k].append(t)
    free = [s for s in slots if s not in act]; sa = R.choice(free); act[sa] = ('src', a, R.randrange(D), 'agent'); free.remove(sa); ls = sorted(R.sample(free, min(nlat, len(free)))); lat = {}
    levels = [dict(var=f'v{k}', mech=(m := R.randrange(nmech)), reads=[f's{i}' for i in R.sample(range(nsrc), FAM[kinds[m]][0])]) for k in range(nlev)]
    for j, s in enumerate(ls):
        m = R.randrange(nmech); pool = [f's{i}' for i in range(nsrc)]+[f'v{k}' for k in range(nlev)]+[f'l{i}' for i in range(j)][-lpool:]
        lat[j] = dict(var=f'l{j}', slot=s, mech=m, reads=R.sample(pool, FAM[kinds[m]][0])); act[s] = ('latch', j)
        if R.random() < triggered: lat[j]['trig'] = R.randrange(nsrc)
    free = [s for s in slots if s not in act]
    for s in free:
        if R.random() < ext: act[s] = ('src', R.randrange(nsrc), R.randrange(D), 'ext')
    d = {(s, i): R.randint(0, td) for s in act for i in range(2)}   # exogenous read delays, common to both worlds
    def world(agent):
        S = [{**{f's{i}': v for i, v in enumerate(src0)}, **{f'l{j}': 0 for j in lat}, **{L['var']: f(kinds[L['mech']], th[L['mech']], tuple(src0[int(r[1:])] for r in L['reads'])) for L in levels}}]; log = []
        for s in slots:
            z = dict(S[-1]); q = act.get(s); view = lambda rs: tuple(S[max(0, s-1-d[s, i])][r] for i, r in enumerate(rs))
            if q and q[0] == 'src' and (agent or q[3] != 'agent'): z[f's{q[1]}'] = q[2]; log.append(dict(slot=s, var=f's{q[1]}', value=q[2], who=q[3]))
            elif q and q[0] == 'latch':
                L = lat[q[1]]; fire = 'trig' not in L or any(e['var'] == f"s{L['trig']}" and s-6 <= e['slot'] < s for e in log)
                if fire: z[L['var']] = f(kinds[L['mech']], th[L['mech']], view(L['reads'])); log.append(dict(slot=s, var=L['var'], value=z[L['var']], who='latch'))
            elif q and q[0] == 'level':
                L = levels[q[1]]; y = f(kinds[L['mech']], th[L['mech']], view(L['reads']))
                if y != z[L['var']]: z[L['var']] = y; log.append(dict(slot=s, var=L['var'], value=y, who='level'))
            S.append(z)
        return S, log
    S, log = world(True); C, clog = world(False); fired = {e['var'] for e in log if e['who'] == 'latch'}
    I = dict(D=D, delta=delta, Lam=Lam, kinds=kinds, thetas=[[t] if known else list(NOMINAL[k]) for k, t in zip(kinds, th)], nsrc=nsrc, src0=src0, agent=a, T=T,
        log=[e for e in log if e['who'] in ('agent', 'ext')], latches=[dict(var=L['var'], slot=L['slot'], mech=L['mech'], reads=L['reads'], y=S[-1][L['var']], **({'trig': L['trig']} if 'trig' in L else {})) for L in lat.values() if L['var'] in fired],
        levels=[dict(L, init=S[0][L['var']], writes=[dict(slot=e['slot'], value=e['value']) for e in log if e['var'] == L['var']]) for L in levels])
    fresh = {L['var']: f(kinds[L['mech']], th[L['mech']], tuple(C[-1][r] for r in L['reads'])) for L in I['latches']}   # what re-running the latch now would give
    return I, dict(cf={L['var']: C[-1][L['var']] for L in I['latches']}, fresh=fresh, theta=th, extra=sum((e['slot'], e['var']) not in {(x['slot'], x['var']) for x in log} for e in clog if e['who'] != 'agent'))
