"""Reduction of hidden read positions (sources and latches, no level controllers) to the locked #0054 problem: every version is its own variable (SSA),
and each combination of distinct versions in the windows becomes one provenance candidate. Uses graph54/solve.py unchanged."""
import itertools
from asim import *
import solve as S54
from model import Instance, Event
def reduce(I):
    assert not I['levels']; name = {}; init = []; ev = []
    def var(k, v0=0): name[k] = len(init); init.append(v0); return name[k]
    vers = {f's{i}': [(0, var((f's{i}', 0), v), v)] for i, v in enumerate(I['src0'])}; items = sorted(I['log']+I['latches'], key=lambda e: e['slot'])
    ag = next((e for e in I['log'] if e['who'] == 'agent'), None)
    # the agent's version is the intervened variable: recorded value = agent's, counterfactual value = the version it replaced
    for e in items:
        if 'who' in e:
            v = var((e['var'], e['slot']), e['value'] if e['who'] != 'agent' else vers[e['var']][-1][2]); vers[e['var']].append((e['slot'], v, init[v]))
            if e['who'] == 'agent': agent = v
        else:
            z = var((e['var'], 0), 0); vers[e['var']] = [(0, z, 0)]; cand = []
            for r in e['reads']:
                h = vers.get(r, []); cur = lambda p: [x for x in h if x[0] <= p or x[0] == 0][-1][1]; cand.append(sorted({cur(p) for p in range(e['slot']-1-I['delta'], e['slot'])}))
            v = var((e['var'], e['slot'])); vers[e['var']].append((e['slot'], v, None)); ev.append(Event(v, tuple((e['mech'], c) for c in itertools.product(*cand)), e['y']))
    hist = [(m, x, f(k, T[0], x)) for m, (k, T) in enumerate(zip(I['kinds'], I['thetas'])) if len(T) == 1 for x in itertools.product(range(D), repeat=FAM[k][0])]   # a known parameter = a complete history
    J = Instance(len(init), tuple(init), agent, ag['value'], ev, I['kinds'], hist, tuple(True for _ in I['kinds'])); return J, {l['var']: name[l['var'], l['slot']] for l in I['latches']}
def solve54(I):
    J, m = reduce(I); P = S54.Prob(J, k=0); a = S54.cut_exact(P); return {v: (a[x] if x in a else P.final[x]) if not P.broken else None for v, x in m.items()}
