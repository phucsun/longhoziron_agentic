"""Map every #0053 case to this model and compare with the locked Unified rule (no sensor). Tests the equivalence theorem."""
import json, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:] = [p for p in sys.path if os.path.abspath(p or '.') != HERE]
sys.path[:0] = [os.path.join(HERE, '../runtime53'), os.path.join(HERE, '../causal24')]
from env53 import generate, simulate, f, OFF, LOCKED, SECONDARY
from bridge import unified
for k in ('model', 'solve'): sys.modules.pop(k, None)                              # an older module has the same name
sys.path.insert(0, HERE)
import model as M, numpy as np
from collections import Counter
FAM53 = [(a, u) for a in (0, 1, 2) for u in range(5)]
M.FAM['e53'] = (1, lambda t, x, u: min(4, t[0]*x[0]+t[1])); M.NOMINAL['e53'] = FAM53; M.QUIET['e53'] = 0
for g in range(5): M.FAM[f'guard{g}'] = (2, lambda t, x, u, g=g: 4 if x[0] == g else x[1]); M.NOMINAL[f'guard{g}'] = [(0,)]; M.QUIET[f'guard{g}'] = 0
import solve as S, exp54
def convert(c):
    s = [c['xa'], 0]; ev = []; kinds = ['e53']; t = c['truth']; deleg = False
    for o in c['program']:
        w = o['who']
        if o.get('path') == 'revisionHistoryLimit': continue                       # untouched by any reader
        resp = min(4, t['a']*s[0]+t['u'])
        if w in ('responder', 'controller'): v, y, cands = 1, resp, ((0, (0,)),); deleg |= w == 'controller'
        elif w == 'unbound': v, y = 1, resp if o['semantic'] == 'response' else o['value']-OFF; cands = ((None, ()), (0, (0,)))
        elif o.get('test'): kinds.append(f"guard{o['test'][1]}"); v = 1; y = 4 if s[0] == o['test'][1] else s[1]; cands = ((len(kinds)-1, (0, 1)),)
        else: v, y, cands = (0 if o['path'] == 'replicas' else 1), o['value'], ((None, ()),)
        ev.append(M.Event(v, cands, y)); s[v] = y
    I = M.Instance(2, (c['x0'], 0), 0, c['xa'], ev, kinds, [], (True,)*len(kinds))
    return I, deleg
def prob(I, c):
    keep = {a for a in (0, 1, 2) if all(any(all(f(a, x, u) == y for x, y in h) for u in range(5)) for h in c['histories'])}
    old = M.NOMINAL['e53']; M.NOMINAL['e53'] = [t for t in FAM53 if t[0] in keep]
    try: return S.Prob(I)
    finally: M.NOMINAL['e53'] = old
C = Counter(); sets = [('ablation', generate('5305302', int(sys.argv[1]))), ('confirm', json.load(open(os.path.join(HERE, '../runtime53/confirm_cases.json'))))]
for nm, cs in sets:
    for c in cs:
        I, deleg = convert(c); P = prob(I, c); q = (nm, 'locked' if c['group'] in LOCKED else c['group'])
        a, l = S.solve(P), S.local_only(P)
        if deleg: a.pop(1, None); l.pop(1, None)
        u = simulate(c, lambda e, s=None: unified(e, None)); C[q, 'n'] += 1; me = all(v is not None for v in a.values())
        C[q, 'exact==unified'] += me == (not u['abstain']); C[q, 'exact==local'] += a == l; C[q, 'commit'] += me; C[q, 'unified commit'] += not u['abstain']
        C[q, 'forest'] += all(exp54.trees(P).values())
for k, v in sorted(C.items(), key=str): print(k, v)
