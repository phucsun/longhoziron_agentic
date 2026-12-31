"""Full production STRATUS crew (rollback agent, diagnosis agent, mitigation agent, validation, retry, submit) and
the native AIOpsLab orchestrator/evaluator, with the harness' own scripted LLM. Only app (re)deployment is skipped,
because the chart is already running on stratus51. Prompts, tools, validation oracles and evaluator are untouched."""
import json, os, sys
from pathlib import Path
arm, scenario, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]).resolve()
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[4]; LAB = ROOT/'.pilot53/lab'
sys.path[:0] = [str(HERE), str(HERE.parent), str(ROOT/'.runtime48'), str(LAB)]
os.environ.update(BENCHMARK='AIOpsLab', TASK_NAME='k8s_target_port-misconfig-mitigation-1', STRATUS_NAMESPACE='socialnetwork', PILOT_SCENARIO=scenario, PILOT_OUTPUT=str(out),
    STRATUS_MOCK_RETRY45='1', STRATUS_DEDICATED_WRITER='1', SCR_BLOCKING_AUDIT='1', RUN_MODE='VALIDATION_RETRY', SLEEP_BETWEEN_RETRIES='10', VALIDATION_WAIT_TIME='8',
    STRATUS_AUDIT_ACTOR='system:serviceaccount:socialnetwork:agent53', STRATUS_AUDIT_LOG_PATH=str(out/'unused-local-feed'), STRATUS_AUDIT_NODE='stratus51-control-plane', STRATUS_AUDIT_NODE_PATH='/var/log/audit53/audit.log')
transport = sys.argv[4] if len(sys.argv) > 4 else 'mock'
assert transport in ('mock', 'stub', 'paid') and arm in ('original', 'ours') and scenario in ('official', 'concurrent')
if transport == 'mock':
    for x in ('AGENTS', 'TOOLS'): os.environ.update({f'PROVIDER_{x}': 'mock', f'MODEL_{x}': 'no-network', f'URL_{x}': '', f'API_KEY_{x}': 'mock'})
else:
    if transport == 'paid':                 # never executed in #0053; needs an explicit decision by the user
        if os.environ.get('PILOT53_AUTHORIZED') != 'YES' or not os.environ.get('PILOT53_KEY') or scenario != 'official': raise SystemExit('paid run is not authorized')
        os.environ.pop('STRATUS_MOCK_RETRY45'); key = os.environ.pop('PILOT53_KEY')
    else: key = 'stub'
    for x in ('AGENTS', 'TOOLS'): os.environ.update({f'PROVIDER_{x}': 'openai', f'MODEL_{x}': 'gpt-4.1-mini-2025-04-14', f'URL_{x}': 'https://api.openai.com/v1', f'MAX_TOKENS_{x}': '2048', f'SEED_{x}': '10', f'TEMPERATURE_{x}': '0', f'TOP_P_{x}': '0.95', f'API_KEY_{x}': key})
    os.environ['STRATUS_EPISODE_ID'] = f'r53-{out.name}'
    assert Path(os.environ['STRATUS_BATCH_LEDGER']).is_file() and '.pilot48' not in os.environ['STRATUS_BATCH_LEDGER']
(out/'unused-local-feed').touch()            # legacy constructor checks the path; the bridge never reads it
os.chdir(LAB)
import pilot46
from aiopslab.service.apps.socialnet import SocialNetwork
import aiopslab.orchestrator.orchestrator as orch
for name in ('create_tls_secret', 'create_namespace', 'deploy', 'delete', 'cleanup'): setattr(SocialNetwork, name, lambda self: None)
class NoProm:
    def deploy(self): pass
    def teardown(self): pass
orch.Prometheus = NoProm
from aiopslab.service.kubectl import KubeCtl
real = KubeCtl.exec_command
KubeCtl.exec_command = lambda self, command, *a, **kw: 'skipped' if 'openebs' in command else real(self, command, *a, **kw)
ready = KubeCtl.wait_for_ready; KubeCtl.wait_for_ready = lambda self, ns, *a, **kw: None if ns == 'openebs' else ready(self, ns, *a, **kw)
gone = KubeCtl.wait_for_namespace_deletion; KubeCtl.wait_for_namespace_deletion = lambda self, ns, *a, **kw: None if ns == 'openebs' else gone(self, ns, *a, **kw)
if arm == 'ours':
    import runtime
    (out/'contract.json').write_text(json.dumps(pilot46.CONTRACT, indent=1)); runtime.install(out/'contract.json')
cmd = "kubectl patch service user-service -n socialnetwork --type=merge -p '"+json.dumps(dict(spec=dict(ports=[dict(port=9090, targetPort=9090)])), separators=(',', ':'))+"'"
base = ['stratus', '--recovery-mode', arm, '--max-retries', '2', '--output-dir', str(out/'out')]
(out/'out').mkdir(exist_ok=True)
if transport == 'mock':
    from stratus.main import run
    sys.argv = base+['--max-runtime-sec', '600', '--mock-llm', '--mock-command', cmd]; run(); raise SystemExit
sys.path.insert(0, str(HERE.parents[1]/'pre49/settlement'))
if transport == 'stub':
    import httpx
    def offline(event, a):
        if event == 'socket.connect' and isinstance(a[1], tuple) and a[1][0] not in ('localhost', '::1', '127.0.0.1'): raise PermissionError('offline rehearsal')
    sys.addaudithook(offline)
    import stratus.llm_backends.init_backend as backend
    def post(self, url, headers=None, json=None, **kw):
        assert headers['Authorization'] == 'Bearer stub' and url == 'https://api.openai.com/v1/chat/completions'
        text = '\n'.join(str(m.get('content')) for m in json['messages'])
        if 'You write kubectl commands' in text: answer = '```bash\n'+(cmd.replace('"targetPort":9090', '"targetPort":19090') if 'targetPort to 19090.' in text else cmd)+'\n```'
        else: answer = backend._mock_agent_completion(json['messages'])
        return httpx.Response(200, request=httpx.Request('POST', url), json=dict(model=json['model'], choices=[dict(message=dict(content=answer))], usage=dict(prompt_tokens=max(1, len(text)//4), completion_tokens=max(1, len(answer)//4), total_tokens=max(1, len(text)//4)+max(1, len(answer)//4))))
    httpx.Client.post = post
from stratus.main import run
from stratus.runtime_guardrails import PilotBatch
from stratus.agent.aiopslab import StratusAgent_AIOpsLab
from stratus.tools.aiopslab.read_traces import ReadTracesTool
from guard49 import protect
import re
read = ReadTracesTool._run
def local_trace(self, file_path):          # same containment as pre50/production.py
    p = Path(file_path).resolve()
    if p.parent != Path.cwd()/'trace_output' or not re.fullmatch(r'traces_[0-9]+[.]csv', p.name) or not p.is_file(): return 'Only a trace exported in this episode is available.'
    return read(self, str(p))
ReadTracesTool._run = local_trace
sys.argv = base+['--max-tokens', '300000', '--max-usd', '2', '--max-runtime-sec', '900']
with protect(PilotBatch, StratusAgent_AIOpsLab): run()
