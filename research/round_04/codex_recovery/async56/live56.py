"""Live test in ONE namespace created here (async56). live56.py OUTDIR SEED NA NB CONC
Read-from is observed, never inferred from a formula: every version of the source carries a unique tag that the reader copies.
Part A  native deployment-controller: Deployment annotation tag -> copied to its ReplicaSet.
Part B  native kubelet: ConfigMap value tag -> container environment, latched at start.
Order of events = resourceVersion (one etcd revision counter), not clocks."""
import json, os, random, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
from kubernetes import client, config, watch
NS = 'async56'; OUT, SEED, NA, NB, CONC = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:6]); os.makedirs(OUT, exist_ok=True)
config.load_kube_config(os.environ['KUBECONFIG']); assert config.list_kube_config_contexts(os.environ['KUBECONFIG'])[1]['name'] == 'kind-stratus51'
core, apps = client.CoreV1Api(), client.AppsV1Api(); api = client.ApiClient()
Q, POLL, TIMEOUT = 3.0, 0.25, 60.0                       # quiescence: no new version of any object of the trial for Q seconds
lock = threading.Lock(); raw = open(f'{OUT}/watch.jsonl', 'w'); act = open(f'{OUT}/actions.jsonl', 'w'); H = {}; last = {}; stop = False
def rec(f, **k):
    with lock: f.write(json.dumps(k)+'\n'); f.flush()
def watcher(kind, fn):
    rv = None
    while not stop:
        try:
            for e in watch.Watch().stream(fn, NS, resource_version=rv or '0', timeout_seconds=600):
                o = api.sanitize_for_serialization(e['object']); m = o['metadata']; rv = m['resourceVersion']; t = time.time(); tr = m.get('labels', {}).get('trial')
                m.pop('managedFields', None); rec(raw, t=t, kind=kind, ev=e['type'], o=o)
                with lock:
                    H.setdefault((kind, m['name']), []).append((int(rv), t, e['type'], o))
                    if tr: last[tr] = t
                if stop: break
        except Exception as x: rec(act, t=time.time(), error=f'watch {kind} {type(x).__name__} {str(x)[:120]}'); time.sleep(.2)
def quiet(tr, t0):
    while time.time()-t0 < TIMEOUT:
        if time.time()-max(last.get(tr, 0), t0) >= Q: return last.get(tr, 0), True
        time.sleep(POLL)
    return last.get(tr, 0), False
def dep(name, replicas, containers, ann=None):
    L = dict(trial=name)
    return dict(apiVersion='apps/v1', kind='Deployment', metadata=dict(name=name, labels=L, annotations=ann or {}), spec=dict(replicas=replicas, selector=dict(matchLabels=L), template=dict(metadata=dict(labels=L),
        spec=dict(terminationGracePeriodSeconds=0, automountServiceAccountToken=False, containers=containers))))
def A(i):
    R = random.Random(f'{SEED}/A/{i}'); n = f'a-{i:03d}'; k = 0; tag = lambda: {'tag56': f'{n}.{k}'}
    ctr = lambda e: [dict(name='c', image='registry.k8s.io/pause:3.10', imagePullPolicy='IfNotPresent', env=[dict(name='E', value=str(e))])]
    apps.create_namespaced_deployment(NS, dep(n, R.randint(1, 3), ctr(0), tag())); env = 0
    for burst in range(2):
        t0 = time.time(); quiet(n, t0)
        for _ in range(5):
            k += 1; b = dict(metadata=dict(annotations=tag()), spec=dict(replicas=R.randint(0, 3)))
            if R.random() < .3: env += 1; b['spec']['template'] = dict(spec=dict(containers=[dict(name='c', env=[dict(name='E', value=str(env))])]))
            apps.patch_namespaced_deployment(n, NS, b); time.sleep(R.choice([0, .02, .1, .5]))
        t1 = time.time(); l, ok = quiet(n, t1); rec(act, part='A', trial=n, burst=burst, tag=f'{n}.{k}', t_end=t1, last=l, quiet=ok, settle=l-t1)
    apps.delete_namespaced_deployment(n, NS)
def B(i):
    R = random.Random(f'{SEED}/B/{i}'); n = f'b-{i:03d}'; P = 4; kind = ['agent', 'external', 'cold'][i % 3]; V = []; L = dict(trial=n)
    def put(who, v):
        o = core.patch_namespaced_config_map(n, NS, dict(data=dict(CFG=v))); V.append(dict(rv=int(o.metadata.resource_version), t=time.time(), who=who, v=v))
    o = core.create_namespaced_config_map(NS, dict(metadata=dict(name=n, labels=L), data=dict(CFG=f'good0.{n}'))); V.append(dict(rv=int(o.metadata.resource_version), t=time.time(), who='init', v=f'good0.{n}'))
    ctr = [dict(name='c', image='docker.io/library/redis:6.2.4', imagePullPolicy='IfNotPresent', command=['sh', '-c', 'echo "CFG=$CFG"; exec sleep 3600'], env=[dict(name='CFG', valueFrom=dict(configMapKeyRef=dict(name=n, key='CFG')))])]
    t0 = time.time()+1.2; bad = t0+(R.uniform(-1, 3) if kind != 'cold' else 8); fix = bad+R.uniform(.5, 3); ev = [(t0, 'deploy'), (bad, 'agent'), (fix, 'recover')]
    if kind == 'external': ev.append((R.uniform(t0-1, fix+.5), 'external'))
    cf = f'good0.{n}'
    for t, w in sorted(ev):
        time.sleep(max(0, t-time.time()))
        if w == 'deploy': apps.create_namespaced_deployment(NS, dep(n, P, ctr))
        elif w == 'agent': put('agent', f'bad.{n}')
        elif w == 'external': cf = f'good1.{n}'; put('external', cf)
        elif w == 'recover':
            if V[-1]['who'] == 'agent': put('recover', cf)     # the source is restored unless another writer already replaced it
            tr = time.time()
    l, ok = quiet(n, tr); pods = {}
    for p in core.list_namespaced_pod(NS, label_selector=f'trial={n}').items:
        try: v = core.read_namespaced_pod_log(p.metadata.name, NS).split('\n')[0][4:]
        except Exception as x: v = None
        pods[p.metadata.name] = dict(value=v, restarts=sum(c.restart_count for c in p.status.container_statuses or []))
    rec(act, part='B', trial=n, kind=kind, versions=V, t_recover=tr, last=l, quiet=ok, pods=pods, cf=cf)
    # execute the certificate online: window = versions current between binding and Running, in revision order
    act_on = []
    for name in pods:
        with lock: h = list(H.get(('pod', name), []))
        lo = min((r for r, _, _, o in h if o['spec'].get('nodeName')), default=0); hi = min((r for r, _, _, o in h if o['status'].get('phase') == 'Running'), default=10**18)
        c = [x for j, x in enumerate(V) if x['rv'] <= hi and (j+1 == len(V) or V[j+1]['rv'] > lo)]
        if any(x['who'] == 'agent' for x in c): act_on.append((name, all(x['who'] == 'agent' for x in c)))
    looked = [m for m, sure in act_on if not sure]; kill = [m for m, sure in act_on if sure or (pods[m]['value'] or 'bad').startswith('bad')]
    t2 = time.time()
    for m in kill: core.delete_namespaced_pod(m, NS, grace_period_seconds=0)
    l2, ok2 = quiet(n, t2) if kill else (t2, True); after = {}
    for p in core.list_namespaced_pod(NS, label_selector=f'trial={n}').items:
        if p.metadata.deletion_timestamp: continue
        try: after[p.metadata.name] = core.read_namespaced_pod_log(p.metadata.name, NS).split('\n')[0][4:]
        except Exception: after[p.metadata.name] = None
    rec(act, part='B-exec', trial=n, looked=len(looked), killed=len(kill), after=after, quiet=ok2, settle=l2-t2)
    apps.delete_namespaced_deployment(n, NS); core.delete_namespaced_config_map(n, NS)
W = [threading.Thread(target=watcher, args=a, daemon=True) for a in (('pod', core.list_namespaced_pod), ('cm', core.list_namespaced_config_map), ('dep', apps.list_namespaced_deployment), ('rs', apps.list_namespaced_replica_set))]
[w.start() for w in W]; time.sleep(1)
def safe(f, i):
    try: f(i)
    except Exception as x: rec(act, t=time.time(), trial=f'{f.__name__}{i}', error=f'{type(x).__name__} {str(x)[:200]}')
with ThreadPoolExecutor(CONC) as ex: list(ex.map(lambda q: safe(*q), [(A, i) for i in range(NA)]+[(B, i) for i in range(NB)]))
time.sleep(4); stop = True; raw.flush(); act.flush(); print('done')
os._exit(0)
