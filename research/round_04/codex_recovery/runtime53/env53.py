"""Scenario generator and offline environment. Truth (a,u,semantics) never enters Evidence."""
import json, random
from copy import deepcopy
from bridge import Evidence, Step, Mechanism
LOCKED = ('agent_only', 'independent', 'same_field', 'aba', 'endogenous', 'controller', 'missing_provenance', 'race')
SECONDARY = ('predicate', 'composed')
X, Y, Z = ('replicas',), ('minReadySeconds',), ('revisionHistoryLimit',)
OFF = 10
MECH = dict(input=X, output=Y, slopes=[0, 1, 2], shocks=[0, 1, 2, 3, 4], cap=4, offset=OFF)
def f(a, x, u): return OFF + min(4, a*x+u)

def generate(seed, n, strata=LOCKED+SECONDARY):
    """x0, delta, a, u and histories keep the #0052 distribution. No rejection sampling."""
    out = []
    for g in strata:
        R = random.Random(f'{seed}/{g}')
        for i in range(n):
            x0 = R.choice([0, 1, 2]); xa = min(4, x0+R.choice([1, 2])); a = R.choice([0, 1, 2]); u = R.randrange(5)
            z0 = R.randrange(3)
            lit = lambda p, v, t=None: dict(who='literal', path=p[0], value=v, test=t)
            other = lambda: R.choice([v for v in range(5) if v != xa])
            resp = dict(who='responder')
            prog = {'agent_only': lambda: [], 'independent': lambda: [lit(Z, R.randrange(3, 8))],
                    'same_field': lambda: [lit(X, other())], 'aba': lambda: [lit(X, x0), lit(X, xa)],
                    'endogenous': lambda: [resp], 'controller': lambda: [dict(who='controller')],
                    'missing_provenance': lambda: [dict(who='unbound', semantic=['literal', 'response'][i % 2],
                                                       value=OFF+R.randrange(5))],
                    'race': lambda: [[lit(Z, R.randrange(3, 8))], [lit(X, other())], [resp]][i % 3],
                    'predicate': lambda: [lit(Y, OFF+R.choice([5, 6, 7]), [X[0], xa])],
                    'composed': lambda: R.choice([[lit(X, other()), resp], [resp, lit(X, other())],
                                                  [resp, lit(Z, R.randrange(3, 8)), resp],
                                                  [lit(X, x0), lit(X, xa), resp]])}[g]()
            hist = []
            for hx in (0, 1):
                hu = R.randrange(5); hist.append([[0, f(a, 0, hu)], [hx, f(a, hx, hu)]])
            out.append(dict(case=f'{g}-{i:03d}', group=g, index=i, x0=x0, xa=xa, z0=z0, program=prog,
                            histories=hist, truth=dict(a=a, u=u)))
    return out

def contract(c):
    """Public part, identical for every method."""
    return dict(mechanism=MECH, histories=c['histories'], semantics=['literal', 'response'])

def base_spec(c): return {'replicas': c['x0'], 'minReadySeconds': OFF, 'revisionHistoryLimit': c['z0']}
def value(op, spec, t):
    if op['who'] in ('responder', 'controller') or op.get('semantic') == 'response': return f(t['a'], spec['replicas'], t['u'])
    return op['value']
def run_program(spec, prog, t, record=None):
    """Environment transition; record collects public Steps."""
    s = deepcopy(spec)
    for op in prog:
        w = (op.get('path') or Y[0],); v = value(op, s, t)
        tests = (((op['test'][0],), op['test'][1]),) if op.get('test') else ()
        ok = all(s[p[0]] == q for p, q in tests)
        if ok: s[w[0]] = v
        if record is not None and ok:
            kind = {'literal': 'assignment', 'unbound': 'unattributed'}.get(op['who'], 'response')
            m = Mechanism.of(dict(MECH, reconciles=op['who'] == 'controller')) if kind != 'assignment' else None
            record.append(Step(kind, deepcopy(s), tests, ((w, v),), m))
    return s
def converge(c, s):
    if any(op['who'] == 'controller' for op in c['program']):
        s = dict(s, minReadySeconds=f(c['truth']['a'], s['replicas'], c['truth']['u']))
    return s
def simulate(c, rule, guard=True):
    """Same transaction loop as the runtime: plan, (race), guarded commit, one replan."""
    b = base_spec(c); post = dict(b, replicas=c['xa']); steps = [Step('agent', post)]
    race = c['group'] == 'race'; live = post
    if not race: live = run_program(post, c['program'], c['truth'], steps)
    reads = 0
    def sensor():
        nonlocal reads
        reads += 1; assert reads <= 2; return c['truth']['u']
    from bridge import Unknown
    pre, reason, done = live, None, False
    for attempt in range(2):
        try: d = rule(Evidence(b, live, list(steps), [[(x, y, None) for x, y in h] for h in c['histories']], ('literal', 'response')), sensor)
        except Unknown as e: reason = str(e); break
        if race:
            race = False; new = run_program(live, c['program'], c['truth'], steps); moved = True; pre = new
        else: new, moved = live, False
        if moved and d.guarded and guard: live = new; continue
        if d.guarded and moved:                       # unguarded sparse patch (ablation)
            live = dict(new, **{k: v for k, v in d.target.items() if v != live[k]})
        else: live = d.target
        done = True; break
    if race: pre = live = run_program(live, c['program'], c['truth'], steps)
    final = converge(c, live); target = converge(c, run_program(b, c['program'], c['truth']))
    return score(c, pre, final, target, reason if not done else None, reads)
def written(c): return sorted({op.get('path') or Y[0] for op in c['program']})
def score(c, pre, final, target, reason, reads):
    ext = written(c); keys = ('replicas', 'minReadySeconds', 'revisionHistoryLimit')
    return dict(case=c['case'], group=c['group'], exact=all(final[k] == target[k] for k in keys),
                success=reason is None and all(final[k] == target[k] for k in keys),
                harm=any(pre[k] == target[k] != final[k] for k in keys), abstain=reason is not None, reason=reason, reads=reads,
                preserved=sum(final[k] == target[k] for k in ext), external=len(ext),
                changed_response=pre['minReadySeconds'] != target['minReadySeconds'] and Y[0] in ext)
