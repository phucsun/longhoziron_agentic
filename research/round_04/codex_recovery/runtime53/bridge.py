"""#0053 decision core: ordered twin replay evaluated inside the unmodified Direct24 rule.

Inherited: finite compatible worlds + one-read rule (causal24/core.py, #0024/#0028);
ordered event/predicate semantics (pre49/semantic.py, #0049); owner reversal (#0023).
System integration: audit parsing. No new solver: `decide` is called as-is and only its
reference evaluation is changed from f(x_ref,u) to "replay the whole history without a".
Nothing here reads a goal, an evaluator, a scenario label or a hidden parameter.
"""
import json, sys
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
for p in ('causal24', 'pre49', 'effect23'):
    if str(ROOT/p) not in sys.path: sys.path.insert(0, str(ROOT/p))
from core import decide, learn                      # Direct24, unmodified
from semantic import Unknown, need, changes, overlap
from effects import normalize, reverse

TWIN = object()

def at(obj, path):
    for k in path:
        try: obj = obj[k]
        except (KeyError, IndexError, TypeError): raise Unknown('unsupported path')
    return obj
def put(obj, path, value):
    at(obj, path)
    at(obj, path[:-1])[path[-1]] = deepcopy(value)

@dataclass(frozen=True)
class Mechanism:
    """Public contract y = offset + min(cap, a*code(x)+u); a and u are NOT given."""
    input: tuple; output: tuple; slopes: tuple; shocks: tuple; cap: int
    offset: int = 0; reconciles: bool = False; codes: tuple = ()
    @staticmethod
    def of(d):
        return Mechanism(tuple(d['input']), tuple(d['output']), tuple(d['slopes']), tuple(d['shocks']),
                         d['cap'], d.get('offset', 0), d.get('reconciles', False),
                         tuple((str(k), v) for k, v in (d.get('codes') or {}).items()))
    def code(self, x):
        if not self.codes: return int(x)
        table = dict(self.codes); need(str(x) in table, 'input outside mechanism domain')
        return table[str(x)]
    def __call__(self, a, x, u): return self.offset + min(self.cap, a*self.code(x)+u)

@dataclass
class Step:
    """One committed event. kind: agent | removed | invariant | assignment | response | unattributed"""
    kind: str
    state: dict                      # factual spec after the event
    tests: tuple = (); writes: tuple = ()
    mechanism: Mechanism = None
    token: str = ''; before: str = ''; after: str = ''

@dataclass
class Evidence:
    base: dict; live: dict; steps: list; histories: list = field(default_factory=list)
    semantics: tuple = ()            # declared candidates for an unattributed writer
    @property
    def post(self): return self.steps[0].state
    @property
    def external(self): return [s for s in self.steps if s.kind in ('assignment', 'response', 'unattributed')]

def verify(ev):
    """Every factual transition must be explained by its record; otherwise evidence is incomplete."""
    need(ev.steps and ev.steps[0].kind == 'agent', 'missing agent receipt')
    prev = ev.steps[0].state; rows = []
    for i, s in enumerate(ev.steps[1:], 1):
        if s.kind == 'invariant': need(s.state == prev, 'invariant violation')
        elif s.kind != 'removed':
            need(s.kind in ('assignment', 'response', 'unattributed'), 'unknown dependency')
            for p, v in s.tests: need(at(prev, p) == v, 'invalid factual guard')
            pred = deepcopy(prev)
            for p, v in s.writes: put(pred, p, v)
            need(pred == s.state, 'unexpected effect or admission')
            if s.mechanism:
                need(len(s.writes) == 1 and s.writes[0][0] == s.mechanism.output, 'write outside mechanism contract')
                rows.append((i, at(prev, s.mechanism.input), s.writes[0][1]))
        prev = s.state
    need(prev == ev.live, 'uncovered suffix')
    return rows

def twin(ev, a, u, semantic, recompute=True, predicates=True):
    s = deepcopy(ev.base)
    for e in ev.steps[1:]:
        if e.kind in ('invariant', 'removed'): continue
        response = e.kind == 'response' or (e.kind == 'unattributed' and semantic == 'response')
        if response and recompute:
            put(s, e.mechanism.output, e.mechanism(a, at(s, e.mechanism.input), u))
        elif not predicates or all(at(s, p) == v for p, v in e.tests):
            for p, v in e.writes: put(s, p, v)
    return s

@dataclass
class Decision:
    target: dict = None; reason: str = ''; reads: int = 0; delegated: tuple = ()
    worlds: int = 0; recomputed: list = field(default_factory=list); guarded: bool = True

class World:
    """A Direct24 mechanism. On an observed row it is f(x,u); on TWIN it is the replayed history."""
    def __init__(self, ev, a, semantic, delegated, opts):
        self.ev, self.a, self.semantic, self.delegated, self.opts = ev, a, semantic, delegated, opts
    def __call__(self, x, u):
        if x is TWIN:
            t = twin(self.ev, self.a, u, self.semantic, **self.opts)
            for p in self.delegated: put(t, p, at(self.ev.live, p))   # left to its controller
            return json.dumps(t, sort_keys=True)
        i, value, observed = x
        e = self.ev.steps[i]
        if e.kind == 'unattributed' and self.semantic == 'literal': return observed
        return e.mechanism(self.a, value, u)

def unified(ev, sensor=None, recompute=True, predicates=True, project=True, consensus=True, query=True, attribute=True):
    """Full rule. Keyword switches exist only for the component ablation."""
    rows = verify(ev)
    unknown = any(e.kind == 'unattributed' for e in ev.steps)
    if unknown: need(ev.semantics and attribute and recompute, 'unknown dependency')
    mechs = {e.mechanism for e in ev.steps if e.mechanism}
    need(len(mechs) <= 1, 'several mechanisms are outside the shared-shock contract')
    opts = dict(recompute=recompute, predicates=predicates)
    delegated = tuple(m.output for m in mechs if m.reconciles) if project else ()
    if not mechs or not recompute:
        return Decision(twin(ev, None, None, None, **opts), 'ordered replay')
    m, = mechs
    slopes = learn([_Slope(m, a) for a in m.slopes], m.shocks, ev.histories)
    models = [World(ev, f.a, s, delegated, opts) for f in slopes for s in (ev.semantics if unknown else (None,))]
    observed = [((i, x, y), y, None) for i, x, y in rows]
    from core import compatible
    worlds = compatible(models, m.shocks, observed)
    need(worlds, 'no compatible world')
    if consensus:
        out, reads = decide(models, m.shocks, observed, TWIN, sensor if query else None)
        if out is None: raise Refused('non-identifiable recovery action', reads, len(worlds))
    else:
        f, u = worlds[0]; out, reads = f(TWIN, u), 0
    target = json.loads(out)
    diff = [dict(event=i, path=list(m.output), factual=y, counterfactual=at(target, m.output),
                 delegated=bool(delegated)) for i, _, y in rows]
    return Decision(target, 'Direct24 unanimous twin replay', reads, delegated, len(worlds), diff)

class Refused(Unknown):
    def __init__(self, why, reads=0, worlds=0): super().__init__(why); self.reads, self.worlds = reads, worlds

class _Slope:
    """Public histories are recorded in mechanism codes, so x is already a code here."""
    def __init__(self, m, a): self.m, self.a = m, a
    def __call__(self, x, u): return self.m.offset + min(self.m.cap, self.a*x+u)

# ---------------------------------------------------------------- baselines, same evidence
def _agent_paths(ev): return [p for p in changes(ev.base, ev.post)]
def owner(ev, sensor=None):
    """#0023/#0050 definition: undo agent-written leaves unless an external writer touched them later."""
    verify(ev); hist = [(True, ev.base, ev.post)]; prev = ev.post
    for e in ev.steps[1:]:
        if e.kind in ('assignment', 'response', 'unattributed'): hist.append((False, prev, e.state))
        prev = e.state
    return Decision(reverse(hist, ev.live, '', 'owner', None), 'last-writer ownership')
def owner_legacy52(ev, sensor=None):
    """The arm actually executed in #0052: undo agent-written leaves regardless of later writers."""
    verify(ev); t = deepcopy(ev.live)
    for p in _agent_paths(ev): put(t, p, at(ev.base, p))
    return Decision(t, 'agent leaves restored unconditionally')
def owner_dependency(ev, sensor=None):
    """Owner, then cascade: outputs of dependent external writes return to their pre-action value."""
    t = owner(ev).target
    for e in ev.external:
        if e.kind != 'assignment' or e.tests:
            for p, _ in e.writes: put(t, p, at(ev.base, p))
    return Decision(t, 'ownership with dependent cascade')
def three_way(ev, sensor=None):
    verify(ev); t = deepcopy(ev.live)
    for p in _agent_paths(ev):
        if at(ev.live, p) == at(ev.post, p): put(t, p, at(ev.base, p))
    return Decision(t, 'three-way value merge')
def checked(ev, sensor=None):
    verify(ev); need(not ev.external, 'external revision')
    return Decision(deepcopy(ev.base), 'clean revision')
def original(ev, sensor=None):
    return Decision(deepcopy(ev.base), 'snapshot restore', guarded=False)
def _direct(ev, sensor, root):
    rows = verify(ev); need(not any(e.kind == 'unattributed' for e in ev.steps), 'unsupported provenance')
    t = root(ev).target
    if not rows: return Decision(t, 'no response')
    m = ev.steps[rows[-1][0]].mechanism
    if m.reconciles and root is owner: return Decision(t, 'response left to controller', delegated=(m.output,))
    last = rows[-1][0]; x_ref = at(t, m.input)
    if root is owner:                      # the root as ownership restores it when the response happened
        x_ref = at(owner(Evidence(ev.base, ev.steps[last-1].state, ev.steps[:last])).target, m.input)
        if any(overlap(p, m.output) for e in ev.steps[last+1:] for p, _ in e.writes): return Decision(t, 'response overwritten later')
    slopes = learn([_Slope(m, a) for a in m.slopes], m.shocks, ev.histories)
    y, reads = decide(slopes, m.shocks, [(m.code(x), y, None) for _, x, y in rows], m.code(x_ref), sensor)
    if y is None: raise Refused('direct24 abstain', reads)
    if not m.reconciles: put(t, m.output, y)
    return Decision(t, 'direct24 one-step', reads, (m.output,) if m.reconciles else ())
def direct24(ev, sensor=None):
    """As locked in #0052: agent leaves restored unconditionally, then one-step Direct24."""
    return _direct(ev, sensor, owner_legacy52)
def direct24_owner(ev, sensor=None):
    """Strongest simple composition: correct ownership for the root, Direct24 for the response."""
    return _direct(ev, sensor, owner)
def semantic51(ev, sensor=None): return unified(ev, sensor, recompute=False)

METHODS = dict(original=original, checked=checked, three_way=three_way, owner=owner,
               owner_dependency=owner_dependency, direct24=direct24, semantic51=semantic51, unified=unified,
               owner_legacy52=owner_legacy52, direct24_owner=direct24_owner)
