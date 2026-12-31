"""Live paired panel on stratus51: real API server, real audit log, real STRATUS rollback path.
Usage: panel.py run|dev CASES.json OUT.jsonl SHARD NSHARDS"""
import json, os, sys, time, threading, subprocess, copy, logging
from pathlib import Path
from types import SimpleNamespace as NS
import requests
logging.disable(logging.CRITICAL)
os.environ.update(STRATUS_DEDICATED_WRITER='1', SCR_BLOCKING_AUDIT='1')
from runtime import *
from env53 import *
from stratus.tools.mitigation.rollback_tool import RollbackTool
from stratus.utils import _cleanup_kubernetes_yaml
import yaml
CRED = Path(os.environ['PANEL53_CRED']); API = json.loads((CRED/'api.json').read_text())
LAB, TWIN_NS = 'lab53', 'twin53'
who = lambda n: f'system:serviceaccount:{LAB}:{n}'
WRITERS = dict(literal='literal53', responder='responder53', controller='controller53', unbound='unbound53')
ROLES = {who('literal53'): 'literal', who('responder53'): 'responder', who('controller53'): 'reconciler',
         'system:serviceaccount:kube-system:deployment-controller': 'native-controller'}
AUDIT = NodeAudit('stratus51-control-plane', '/var/log/audit53/audit.log')
H = {}
class EnvFail(RuntimeError): pass
ENV = (EnvFail, requests.RequestException, subprocess.TimeoutExpired, subprocess.CalledProcessError)
def http(actor, verb, ns, name='', body=None, typ='json', allow=()):
    if actor not in H:
        s = H[actor] = requests.Session(); s.trust_env = False; s.verify = str(CRED/'ca.crt'); s.headers['Authorization'] = 'Bearer '+API['tokens'][actor]
    r = H[actor].request(verb, f"{API['server']}/apis/apps/v1/namespaces/{ns}/deployments/{name}".rstrip('/'), json=body, headers={'Content-Type': 'application/'+typ}, timeout=10)
    if r.status_code not in allow: r.raise_for_status()
    return r.status_code, r.json()
def get(ns, name): return http('agent53', 'GET', ns, name)[1]
def settle(ns, name):
    end = time.monotonic()+15
    while time.monotonic() < end:
        o = get(ns, name)
        if o['status'].get('observedGeneration') == o['metadata']['generation']:
            time.sleep(.1)
            if rv(get(ns, name)) == rv(o): return o
        time.sleep(.04)
    raise EnvFail('native controller did not observe generation')
def create(ns, name, c):
    lab = {'cell': name}
    http('admin53', 'POST', ns, body=dict(apiVersion='apps/v1', kind='Deployment', metadata=dict(name=name), spec=dict(selector=dict(matchLabels=lab), **base_spec(c),
        template=dict(metadata=dict(labels=lab), spec=dict(schedulingGates=[dict(name='panel53/hold')], containers=[dict(name='c', image='registry.k8s.io/pause:3.10')])))))
    return settle(ns, name)
def patch_op(ns, name, op, t):
    """One external write. Responders read, then write conditionally on the version they read."""
    actor = WRITERS[op['who']]; key = op.get('path') or Y[0]
    for _ in range(20):
        o = get(ns, name); v = value(op, o['spec'], t); ops = [dict(op='replace', path='/spec/'+key, value=v)]
        if op.get('test'): ops.insert(0, dict(op='test', path='/spec/'+op['test'][0], value=op['test'][1]))
        if op['who'] != 'literal': ops.insert(0, dict(op='test', path='/metadata/resourceVersion', value=rv(o)))
        code, _ = http(actor, 'PATCH', ns, name, ops, 'json-patch+json', allow=(422,))
        if code == 200 or op['who'] == 'literal': return code
    raise EnvFail('external writer starved')
class Reconciler(threading.Thread):
    """Controlled level-triggered controller (not a Kubernetes-native one)."""
    def __init__(self, ns, name, t): super().__init__(daemon=True); self.a = ns, name; self.t = t; self.stop = threading.Event()
    def run(self):
        s = requests.Session(); s.trust_env = False; s.verify = str(CRED/'ca.crt'); s.headers['Authorization'] = 'Bearer '+API['tokens']['controller53']
        url = f"{API['server']}/apis/apps/v1/namespaces/{self.a[0]}/deployments/{self.a[1]}"
        while not self.stop.is_set():
            o = s.get(url, timeout=10).json(); v = f(self.t['a'], o['spec']['replicas'], self.t['u'])
            if o['spec']['minReadySeconds'] != v:
                s.patch(url, json=[dict(op='test', path='/metadata/resourceVersion', value=rv(o)), dict(op='replace', path='/spec/minReadySeconds', value=v)], headers={'Content-Type': 'application/json-patch+json'}, timeout=10)
            self.stop.wait(.05)
def external(ns, name, c):
    threads = []
    for op in c['program']:
        if op['who'] == 'controller': r = Reconciler(ns, name, c['truth']); r.start(); threads.append(r); wait_control(ns, name, c)
        else: patch_op(ns, name, op, c['truth'])
    return threads
def wait_control(ns, name, c):
    if not any(o['who'] == 'controller' for o in c['program']): return
    end = time.monotonic()+10
    while time.monotonic() < end:
        o = get(ns, name)['spec']
        if o['minReadySeconds'] == f(c['truth']['a'], o['replicas'], c['truth']['u']): return
        time.sleep(.04)
    raise EnvFail('controlled controller did not converge')
def strip(s): s = copy.deepcopy(s); s.pop('selector'); s['template']['metadata'].pop('labels'); return s
def drop(ns, name): http('admin53', 'DELETE', ns, name, dict(propagationPolicy='Background'))
def twin_truth(c):
    name = 't-'+c['case'].replace('_', '-'); create(TWIN_NS, name, c); th = external(TWIN_NS, name, c); wait_control(TWIN_NS, name, c)
    o = settle(TWIN_NS, name); [x.stop.set() for x in th]; drop(TWIN_NS, name); return o['spec']
def cell(c, method, truth, out):
    name = f"{c['case']}-{method}".replace('_', '-'); threads = []; t0 = time.time()
    if http('agent53', 'GET', LAB, name, allow=(404,))[0] == 200:       # leftover of an interrupted cell
        drop(LAB, name); time.sleep(1)
    b = create(LAB, name, c); node = NS(); nodes = [node]; tool = NS(action_stack=NS(stack=nodes, peek=lambda: nodes[0], pop=nodes.pop))
    d = out/name; d.mkdir(parents=True, exist_ok=True); (d/'recovery_trace.jsonl').unlink(missing_ok=True)
    ctl = BridgeRecovery(NS(namespace=LAB, audit_actor=who('agent53'), audit_log_path='', output_dir=str(d)), dict(contract(c), roles=ROLES), AUDIT, method if method != 'original' else 'unified',
                         sensor=lambda: int(json.loads(kubectl('get', 'configmap', 'u-'+c['case'].replace('_', '-'), '-n', LAB, '-o', 'json'))['data']['u']))
    ctl.journal = True; ctl.offsets[id(node)] = ctl.cursor(); ctl.attach_rollback(tool)
    http('agent53', 'PATCH', LAB, name, [dict(op='replace', path='/spec/replicas', value=c['xa'])], 'json-patch+json'); w = settle(LAB, name)
    ctl.receipts[id(node)] = (('Deployment', name, LAB), b, w)
    race = c['group'] == 'race'
    if not race: threads = external(LAB, name, c)
    wait_control(LAB, name, c); pre = settle(LAB, name)
    def fire():
        nonlocal race, pre, threads
        if race: race = False; threads = external(LAB, name, c); pre = get(LAB, name)
    commit = ctl.commit
    def raced(ref, ops): fire(); return commit(ref, ops)
    ctl.commit = raced; start = time.perf_counter()
    if method == 'original':                         # unmodified STRATUS snapshot rollback
        y = yaml.safe_load(_cleanup_kubernetes_yaml(json.dumps(b))); fire(); RollbackTool.model_construct()._apply_yaml_deployment(y); msg, last = 'Rolled back', {}
    else: msg = tool._run('rollback'); last = ctl.last
    ms = 1000*(time.perf_counter()-start); done = not nodes or method == 'original'; fire()
    wait_control(LAB, name, c); post = settle(LAB, name); [x.stop.set() for x in threads]
    row = score(c, pre['spec'], post['spec'], truth, None if done else last.get('reason', msg), last.get('reads', 0))
    row.update(method=method, ms=ms, attempts=last.get('attempts', 1), whole_spec=strip(normalize(post['spec'])) == strip(normalize(truth)), uid_ok=uid(post) == uid(b), pre={k: pre['spec'][k] for k in base_spec(c)},
               post={k: post['spec'][k] for k in base_spec(c)}, target={k: truth[k] for k in base_spec(c)}, wall=time.time()-t0)
    cur = ctl.offsets[id(node)]; (d/'audit.jsonl').write_text(''.join(json.dumps(e)+'\n' for e in AUDIT.read(cur, name) if e['objectRef'].get('resource') == 'deployments'))
    drop(LAB, name); return row
def kubectl(*a): return subprocess.check_output(['kubectl', *a], text=True, timeout=20)
from bridge import normalize
def attempt(fn, *a):
    """Only environment failures (HTTP, timeouts, non-convergence) repeat; every repeat is logged."""
    for k in range(3):
        try: return fn(*a)
        except ENV as ex:
            for t in threading.enumerate():
                if isinstance(t, Reconciler): t.stop.set()
            with Path(sys.argv[2]).with_suffix('.infra.log').open('a') as fh: fh.write(json.dumps([a[0]['case'], a[1] if len(a) > 1 else 'twin', k, repr(ex)[:300]])+'\n')
            if k == 2: raise
            time.sleep(2)
            if fn is twin_truth and http('agent53', 'GET', TWIN_NS, 't-'+a[0]['case'].replace('_', '-'), allow=(404,))[0] == 200: drop(TWIN_NS, 't-'+a[0]['case'].replace('_', '-')); time.sleep(1)
def main():
    cases, outp, shard, n = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    import random; raw = outp.parent/(outp.stem+'_cells'); mine = outp.with_suffix(f'.{shard}.jsonl')
    done = {(r['case'], r['method']) for r in map(json.loads, mine.read_text().splitlines())} if mine.exists() else set()
    for c in cases[shard::n]:
        order = [m for m in METHODS if (c['case'], m) not in done]; random.Random(c['case']).shuffle(order)
        if not order: continue
        truth = attempt(twin_truth, c); subprocess.run(['kubectl', '--kubeconfig', os.environ['ADMIN53'], 'create', 'configmap', 'u-'+c['case'].replace('_', '-'), '-n', LAB, f"--from-literal=u={c['truth']['u']}"], capture_output=True)
        for m in order:
            row = attempt(cell, c, m, truth, raw)
            with mine.open('a') as fh: fh.write(json.dumps(row)+'\n')
        kubectl('--kubeconfig', os.environ['ADMIN53'], 'delete', 'configmap', 'u-'+c['case'].replace('_', '-'), '-n', LAB)
    print('shard', shard, 'done')
if __name__ == '__main__': main()
