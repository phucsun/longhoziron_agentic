"""POST HOC, exploratory. Written after the locked ablation was read; not part of the confirmation.
Same offline seed and generator as the ablation (5305302). Question: which step produces the 783-case gap between
Unified and Owner+Direct24, and does a few-line rule with the same information close it?"""
import json, sys
from collections import Counter, defaultdict
from copy import deepcopy
from bridge import *
from bridge import _Slope
from core import compatible
from env53 import *
def as_kind(ev, kind):
    """Read every unattributed write as `kind`."""
    s = []
    for e in ev.steps:
        e2 = deepcopy(e)
        if e.kind == 'unattributed': e2.kind = kind; e2.mechanism = e.mechanism if kind == 'response' else None
        s.append(e2)
    return Evidence(ev.base, ev.live, s, ev.histories, ev.semantics)
def has(ev): return any(e.kind == 'unattributed' for e in ev.steps)
def literal_guess(ev, s=None): return direct24_owner(as_kind(ev, 'assignment') if has(ev) else ev, s)
def response_guess(ev, s=None): return direct24_owner(as_kind(ev, 'response') if has(ev) else ev, s)
def agree(ev, s=None):
    """Owner+Direct24 under both readings of the unattributed write; execute only if the two patches coincide.
    No twin replay, no joint world set."""
    if not has(ev): return direct24_owner(ev, s)
    a = direct24_owner(as_kind(ev, 'assignment'), None); b = direct24_owner(as_kind(ev, 'response'), s)
    if a.target != b.target: raise Refused('readings disagree', b.reads)
    return b
def test_reading(ev, s=None):
    """Owner+Direct24 plus one rule for an unattributed write with value y: keep y if the response reading also
    gives y without the agent's change. Otherwise read u once: if no slope explains (x,y) with this u, the write was
    not a response, keep y; if every slope that does still gives y, keep y; else refuse. No twin, no joint worlds."""
    if not has(ev): return direct24_owner(ev, s)
    keep = direct24_owner(as_kind(ev, 'assignment')); rows = verify(ev); i, x, y = rows[-1]; m = ev.steps[i].mechanism; x0 = at(keep.target, m.input)
    A = [a for a in m.slopes if all(any(all(m(a, p, u) == q for p, q, _ in h) for u in m.shocks) for h in ev.histories)]
    fits = lambda us: {m(a, x0, u) for a in A for u in us if m(a, x, u) == y}
    if fits(m.shocks) <= {y}: return keep
    if s and fits([s()]) <= {y}: return keep
    raise Refused('response reading survives and disagrees')
ARMS = dict(unified=unified, direct24_owner=direct24_owner, owner=owner, post_literal_guess=literal_guess, post_response_guess=response_guess, post_agreement=agree, post_test_reading=test_reading)
seed, n = (sys.argv[1], int(sys.argv[2])) if len(sys.argv) > 2 else ('5305302', 1000)
C = generate(int(seed), n, LOCKED+SECONDARY); res = {k: [simulate(c, r) for c in C] for k, r in ARMS.items()}
def row(q): return dict(n=len(q), success=sum(r['success'] for r in q), wrong=sum(not r['abstain'] and not r['exact'] for r in q), abstain=sum(r['abstain'] for r in q), coverage=sum(not r['abstain'] for r in q), harm=sum(r['harm'] for r in q), state_incl_abstain=sum(r['exact'] for r in q), reads=sum(r['reads'] for r in q))
out = {}
for k, q in res.items():
    out[k] = {g: row([r for r in q if r['group'] == g]) for g in LOCKED+SECONDARY}
    print(k.ljust(20), 'missing_prov', out[k]['missing_provenance'], '| locked success', sum(out[k][g]['success'] for g in LOCKED), 'wrong', sum(out[k][g]['wrong'] for g in LOCKED), '| predicate', out[k]['predicate']['success'])
U, B = res['unified'], res['direct24_owner']; gap = [(c, u, b) for c, u, b in zip(C, U, B) if c['group'] in LOCKED and u['success'] != b['success']]
print('gap unified - direct24_owner by stratum: +', Counter(c['group'] for c, u, b in gap if u['success']), '-', Counter(c['group'] for c, u, b in gap if b['success']))
mp = [(c, u) for c, u in zip(C, U) if c['group'] == 'missing_provenance']
print('unified success by hidden semantics x sensor:', Counter((c['program'][0]['semantic'], 'read' if u['reads'] else 'no read') for c, u in mp if u['success']))
print('unified abstain by hidden semantics:', Counter(c['program'][0]['semantic'] for c, u in mp if u['abstain']), 'reasons', Counter(u['reason'] for _, u in mp if u['abstain']))
# the certificate: every remaining reading leaves the written value unchanged when the agent's root change is removed
print('successes where the unattributed output is left at its observed value:', sum(u['success'] and not u['changed_response'] for _, u in mp), '/', sum(u['success'] for _, u in mp))
same = Counter()
for i, c in enumerate(C):
    a, b = U[i], res['post_agreement'][i]; same[c['group'], (a['success'], a['abstain'], a['reads'] > 0) == (b['success'], b['abstain'], b['reads'] > 0), (a['success'], a['abstain']) == (b['success'], b['abstain'])] += 1
print('unified vs post_agreement (same outcome+read, same outcome):', dict(same))
b = res['post_test_reading']; print('unified vs post_test_reading: differing outcomes by stratum', Counter(c['group'] for c, p, q in zip(C, U, b) if (p['success'], p['abstain']) != (q['success'], q['abstain'])), 'reads', sum(r['reads'] for r in U if r['group'] in LOCKED), sum(r['reads'] for r in b if r['group'] in LOCKED))
rej = 0
for c, u in mp:
    if u['success'] and u['reads']:
        o = c['program'][0]; x, y, sh = c['xa'], value(o, dict(replicas=c['xa']), c['truth']), c['truth']['u']
        A = [a for a in (0, 1, 2) if all(any(all(f(a, p, w) == q for p, q in h) for w in range(5)) for h in c['histories'])]
        rej += not any(f(a, x, sh) == y for a in A)
print('certified after a read: response reading refuted by the sensor', rej, '; surviving but invariant', sum(u['success'] and u['reads'] > 0 for _, u in mp)-rej, '; certified without a read', sum(u['success'] and not u['reads'] for _, u in mp))
sig = lambda c: json.dumps([c['x0'], c['xa'], [{k: v for k, v in o.items()} for o in c['program']], c['truth'], c['histories']], sort_keys=True)
print('distinct decision-relevant configurations per 1000 draws:', {g: len({sig(c) for c in C if c['group'] == g}) for g in LOCKED+SECONDARY})
for b in ('owner', 'direct24_owner', 'post_test_reading'): print('mechanism-level (unit = stratum) unified vs', b, {g: out['unified'][g]['success']-out[b][g]['success'] for g in LOCKED if out['unified'][g]['success'] != out[b][g]['success']}, 'else tie')
json.dump(out, open('posthoc.json', 'w'), indent=1)
