"""#0053 STRATUS runtime overlay: kube-apiserver audit -> Evidence -> bridge -> guarded commit -> readback."""
import json, os, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/'pre50'), str(HERE.parent/'pre49')]
from bridge import METHODS, Evidence, Step, Mechanism, Unknown, Refused, need, at, put, verify
sys.path[:0] = [str(HERE.parent/'pre50'), str(HERE.parent/'pre49')]   # effect23 prepends a directory with another `adapter`
from integration import SemanticRecovery          # #0050 parent overlay (receipts, stack, commit)
from adapter import spec, rv, uid, compile_patch, history

class NodeAudit:
    is_mock = False
    """Reads the API server's own audit file inside the kind node. No mirror, no synthetic event."""
    def __init__(self, node, path): self.node, self.path = node, path
    def _sh(self, script, *a):
        return subprocess.run(['docker', 'exec', self.node, 'sh', '-c', script, 'sh', *a], capture_output=True, check=True, timeout=20).stdout
    def cursor(self):
        i, s = self._sh('stat -c "%i %s" "$1"', self.path).split(); return int(i), int(s)
    def read(self, cursor, name):
        inode, offset = cursor
        now, size = self.cursor(); need(now == inode and size >= offset, 'audit log rotated')
        out = self._sh('tail -c +"$2" "$1" | grep -F "\\"name\\":\\"$3\\"" || true', self.path, str(offset+1), name)
        rows = []
        for line in out.splitlines():
            try: rows.append(json.loads(line))
            except json.JSONDecodeError: pass     # unfinished last record: completeness check below decides
        return rows

def writes_of(req, base, current):
    """Literal programs only. Returns tests, writes, tested resourceVersion."""
    need(isinstance(req, list), 'opaque writer request')
    tests, writes, version = [], [], None
    for op in req:
        need('~' not in op['path'], 'path')
        parts = tuple(op['path'].split('/')[1:])
        if op['op'] == 'test' and parts == ('metadata', 'resourceVersion') and not writes: version = op['value']; continue
        need(parts[0] == 'spec' and len(parts) > 1 and not any(p.isdigit() for p in parts), 'path')
        need(op['op'] == 'replace' or (op['op'] == 'test' and not writes), 'program')
        (tests if op['op'] == 'test' else writes).append((parts[1:], op['value']))
    return tuple(tests), tuple(writes), version

def evidence(base, live, events, contract, actor, removed=frozenset(), own_token=None):
    """Bind every committed write of this object, in resourceVersion order, to a public role."""
    need(uid(base) == uid(live), 'uid')
    roles = contract['roles']; seen = set(); ok = []
    for n, e in enumerate(events):
        need(e['stage'] == 'ResponseComplete' and not e.get('impersonatedUser'), 'audit stage')
        need(e['auditID'] not in seen, 'duplicate audit'); seen.add(e['auditID'])
        who, code = e['user']['username'], e['responseStatus']['code']; role = roles.get(who)
        if code >= 400:
            # No effect. Only writers that re-evaluate after a version rejection may be skipped.
            if who == actor or (role == 'native-controller' and code == 409): continue
            # Provably stale: the tested version had already been superseded by a committed write.
            req = e.get('requestObject'); tested = req[0].get('value') if isinstance(req, list) and req and req[0].get('path') == '/metadata/resourceVersion' else None
            need(role in ('responder', 'reconciler', None) and tested and any(o['responseStatus']['code'] == 200 and 'spec' in o.get('responseObject', {})
                 and int(rv(o['responseObject'])) > int(tested) and o['requestReceivedTimestamp'] <= e['stageTimestamp'] for o in events), 'unmodelled rejection'); continue
        need(code == 200 and 'spec' in e.get('responseObject', {}) and uid(e['responseObject']) == uid(base), 'incomplete record or replaced object')
        ok.append((int(rv(e['responseObject'])), e['requestReceivedTimestamp'], n, e))
    steps = []; tip = rv(base); state = spec(base); gen = base['metadata'].get('generation')
    for version, _, _, e in sorted(ok, key=lambda t: t[:3]):
        obj, req, who = e['responseObject'], e['requestObject'], e['user']['username']
        after = spec(obj); role = roles.get(who); sub = e['objectRef'].get('subresource')
        need(version >= int(tip), 'order')
        if gen is not None:
            # A lost spec write (even A->B->A) leaves a hole in metadata.generation.
            need(obj['metadata']['generation'] == gen+(after != state), 'generation gap')
            gen = obj['metadata']['generation']
        meta = dict(token=e['auditID'], before=tip, after=rv(obj))
        if after == state and role == 'native-controller':
            if steps: steps.append(Step('invariant', after, **meta))
        elif who == actor:
            if not steps:
                need(own_token in (None, e['auditID']), 'receipt binding'); steps.append(Step('agent', after, **meta))
            else:
                need(rv(obj) in removed, 'later agent write still in force'); steps.append(Step('removed', after, **meta))
        else:
            need(steps, 'external write before receipt'); need(not sub and e['verb'] == 'patch', 'unsupported operation')
            tests, writes, bound = writes_of(req, base, state)
            mech = None
            if role == 'literal': kind = 'assignment'; need(bound is None, 'version-conditional literal')
            else:
                need(role in ('responder', 'reconciler') or role is None, 'role')
                kind = 'response' if role else 'unattributed'
                if not role: need(contract.get('semantics'), 'unknown provenance')
                need(bound == tip, 'response input not bound to a read version')
                mech = Mechanism.of(dict(contract['mechanism'], reconciles=role == 'reconciler'))
            steps.append(Step(kind, after, tests, writes, mech, **meta))
        tip = rv(obj); state = after
    need(steps, 'missing receipt'); need(tip == rv(live), 'uncovered suffix')
    return Evidence(spec(base), spec(live), steps, [[(x, y, None) for x, y in h] for h in contract.get('histories', [])],
                    tuple(contract.get('semantics') or ()))

REPLANS = 5   # bounded; native status updates also move resourceVersion. Same budget for every method.
class BridgeRecovery(SemanticRecovery):
    """Same transaction for every guarded method; only `rule` differs between arms."""
    def __init__(self, config, contract, audit, method='unified', sensor=None):
        super().__init__(config, audit_source=audit)
        self.contract, self.audit, self.rule, self.method, self.sensor = contract, audit, METHODS[method], method, sensor
        self.offsets, self.removed = {}, {}
    def cursor(self): return self.audit.cursor()
    def observe(self, node, ref, timeout=5):
        """Read object and log until both end at the same version. Log behind: wait. Log ahead: the object
        read is already stale (e.g. a native status update), so read it again. Never plan on a mismatch."""
        end = time.monotonic()+timeout
        while True:
            live = self._get(ref)
            rows = [e for e in self.audit.read(self.offsets[id(node)], ref[1])
                    if (e['objectRef'].get('resource'), e['objectRef'].get('name'), e['objectRef'].get('namespace')) == (ref[0].lower()+'s', ref[1], ref[2])
                    and 'dryRun=' not in e['requestURI'] and e['verb'] not in ('get', 'list', 'watch')]
            seen = [int(rv(e['responseObject'])) for e in rows if e['responseStatus']['code'] == 200 and 'resourceVersion' in e.get('responseObject', {}).get('metadata', {})]
            if seen and max(seen) == int(rv(live)): return live, rows
            if time.monotonic() > end: raise Unknown('audit log does not cover the live version')
            time.sleep(.05)
    def attach_rollback(self, tool):
        self._ensure_journal(); stack = tool.action_stack
        def recover(argument):
            if not stack.stack: return 'No more actions to rollback.'
            node = stack.peek(); reads = 0; started = time.time()
            def sense():
                nonlocal reads
                need(reads == 0, 'sensor budget'); reads += 1
                v = self.sensor(); self.log('sensor_read', value=v); self._u = v; return v
            def cached(): return self._u if reads else sense()   # a replan reuses the same exogenous reading
            try:
                need(id(node) in self.receipts, 'missing verified write receipt')
                ref, b, w = self.receipts[id(node)]; kind, name, ns = ref
                need(ns == self.config.namespace, 'scope'); gone = self.removed.setdefault(uid(b), set())
                for attempt in range(REPLANS):
                    l, rows = self.observe(node, ref)
                    ev = evidence(b, l, rows, self.contract, self.config.audit_actor, gone)
                    self.log('evidence', source='kube-apiserver-audit', steps=[dict(kind=s.kind, token=s.token, before=s.before, after=s.after) for s in ev.steps])
                    d = self.rule(ev, cached if self.sensor else None)
                    ops = compile_patch('ours', uid(b), rv(l), spec(l), d.target, history())
                    need(ops[:2] == [dict(op='test', path='/metadata/'+k, value=l['metadata'][k]) for k in ('uid', 'resourceVersion')], 'guards')
                    self.log('recovery_plan', method=self.method, rule=d.reason, worlds=d.worlds, recomputed=d.recomputed, delegated=d.delegated, ops=ops, rv=rv(l), reads=reads)
                    res = self.commit(ref, ops)
                    if not res.returncode: break
                    need(attempt+1 < REPLANS and rv(self._get(ref)) != rv(l), 'commit rejected'); self.log('stale_plan', rv=rv(l))
                done = json.loads(res.stdout); gone.update((rv(done), ev.steps[0].after))
                self.log('version_guarded_rollback', uid=uid(b), rv=rv(done))
                need(uid(done) == uid(b) and spec(done) == d.target, 'committed state differs from plan')
                back = self._get(ref); seen = spec(back); end = time.monotonic()+3
                need(uid(back) == uid(b), 'readback identity')
                for p in d.delegated: put(seen, p, at(d.target, p))   # owned by its controller, checked below
                need(rv(back) != rv(done) or seen == d.target, 'readback'); drift = seen != d.target
                self.log('readback_verified', rv=rv(back), later_external_change=drift, delegated=d.delegated)
                need(stack.peek() is node, 'stack changed'); stack.pop(); del self.receipts[id(node)]
                self.last = dict(reads=reads, attempts=attempt+1, seconds=time.time()-started)
                return f'Recovered {kind}/{name} using write history, UID/resourceVersion guard and readback.'
            except (Unknown, KeyError, ValueError, TypeError, RuntimeError, OSError, IndexError, subprocess.SubprocessError) as ex:
                self.log('refused', reason=str(ex), reads=reads); self.last = dict(reads=reads, reason=str(ex), seconds=time.time()-started)
                return 'Recovery refused: '+str(ex)
        tool._run = recover

def install(contract_path=None, node=None, log=None):
    """Production entry: replaces STRATUS' WriteHistoryRecovery. Contract is a public JSON file."""
    import stratus.crew as crew
    contract = json.loads(Path(contract_path or os.environ['STRATUS_MECHANISM_CONTRACT']).read_text())
    audit = NodeAudit(node or os.environ['STRATUS_AUDIT_NODE'], log or os.environ['STRATUS_AUDIT_NODE_PATH'])
    crew.WriteHistoryRecovery = lambda config: BridgeRecovery(config, contract, audit)
