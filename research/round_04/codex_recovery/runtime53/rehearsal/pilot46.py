"""#0053 rehearsal identities (module name is fixed by the STRATUS hooks). Agent, literal writer and responder
are three ServiceAccounts. The responder is a controlled client with a public contract, not a native controller."""
import json, os, shlex, subprocess, tempfile, time
from pathlib import Path
NS = 'socialnetwork'; AGENT, LITERAL, RESPONDER = 'agent53', 'literal53', 'responder53'; temp = None
who = lambda n: f'system:serviceaccount:{NS}:{n}'
CODES = {'9090': 0, '9999': 1, '19090': 2}
A, U = 1, 1                                  # hidden truth of the controlled responder; never put in the contract
g = lambda code, u: 600+min(4, A*code+u)
CONTRACT = dict(mechanism=dict(input=['ports', 0, 'targetPort'], output=['sessionAffinityConfig', 'clientIP', 'timeoutSeconds'], slopes=[0, 1, 2], shocks=[0, 1, 2, 3, 4], cap=4, offset=600, codes=CODES),
                histories=[[[0, g(0, 2)], [1, g(1, 2)]], [[0, g(0, 0)], [2, g(2, 0)]]], semantics=['literal', 'response'],
                roles={who(LITERAL): 'literal', who(RESPONDER): 'responder'})
def k(*a, env=None): return subprocess.check_output(['kubectl', '-n', NS, *a], text=True, timeout=25, env=env)
def setup():
    global temp
    temp = tempfile.TemporaryDirectory(prefix='pilot53-'); cleanup_rbac()
    k('create', 'role', 'pilot53-writer', '--verb=get,list,patch', '--resource=services,deployments.apps,statefulsets.apps,daemonsets.apps')
    k('create', 'role', 'pilot53-pods', '--verb=get,list', '--resource=pods')
    for n in (AGENT, LITERAL, RESPONDER):
        k('create', 'sa', n); k('create', 'rolebinding', 'pilot53-'+n, '--role=pilot53-writer', f'--serviceaccount={NS}:{n}')
        c = json.loads(k('config', 'view', '--minify', '--raw', '-o', 'json')); c['users'][0]['user'] = {'token': k('create', 'token', n, '--duration=30m').strip()}
        c['contexts'][0]['context']['namespace'] = NS; f = Path(temp.name)/n; f.write_text(json.dumps(c))
        if json.loads(k('--kubeconfig', str(f), 'auth', 'whoami', '-o', 'json'))['status']['userInfo']['username'] != who(n): raise RuntimeError('pilot identity mismatch')
    k('create', 'rolebinding', 'pilot53-pods', '--role=pilot53-pods', f'--serviceaccount={NS}:{AGENT}')
    os.environ['PILOT_AGENT_CONFIG'] = str(Path(temp.name)/AGENT)
    for verb, res, want in (('get', 'pods', 'yes'), ('patch', 'services', 'yes'), ('patch', 'pods', 'no'), ('delete', 'services', 'no')):
        if subprocess.run(['kubectl', '-n', NS, 'auth', 'can-i', verb, res], env=env(), capture_output=True, text=True).stdout.strip() != want: raise RuntimeError('RBAC mismatch')
    print('POD_RBAC_VERIFIED', flush=True)
def env(role=AGENT): return dict(PATH=os.environ['PATH'], HOME=temp.name, KUBECONFIG=str(Path(temp.name)/role))
def check(command):
    args = shlex.split(command)
    if args[0] != 'kubectl' or args[1] not in ('get', 'describe', 'patch', 'apply'): raise ValueError('pilot allows get/describe/patch/apply only')
    return args
def invoke(command, **kw): return subprocess.run(shlex.split(command), env=env(), timeout=30, **kw)
def intervene():
    """Runs once, right after the wrong mitigation has been committed by the agent."""
    out = Path(os.environ['PILOT_OUTPUT'])/'external.jsonl'
    if os.environ['PILOT_SCENARIO'] == 'official' or out.exists(): return
    svc = json.loads(k('get', 'svc', 'user-service', '-o', 'json', env=env(LITERAL)))
    if svc['spec']['ports'][0]['targetPort'] != 19090: return
    def patch(role, ops): return json.loads(k('patch', 'svc', 'user-service', '--type=json', '-p', json.dumps(ops), '-o', 'json', env=env(role)))
    one = patch(LITERAL, [dict(op='replace', path='/spec/internalTrafficPolicy', value='Local')])
    y = g(CODES[str(one['spec']['ports'][0]['targetPort'])], U)
    two = patch(RESPONDER, [dict(op='test', path='/metadata/resourceVersion', value=one['metadata']['resourceVersion']), dict(op='replace', path='/spec/sessionAffinityConfig/clientIP/timeoutSeconds', value=y)])
    out.write_text(''.join(json.dumps(dict(writer=w, rv=o['metadata']['resourceVersion'], t=time.time()))+'\n' for w, o in (('literal', one), ('responder', two))))
def cleanup_rbac():
    k('delete', 'rolebinding', *('pilot53-'+n for n in (AGENT, LITERAL, RESPONDER, 'pods')), '--ignore-not-found'); k('delete', 'role', 'pilot53-writer', 'pilot53-pods', '--ignore-not-found'); k('delete', 'sa', AGENT, LITERAL, RESPONDER, '--ignore-not-found')
