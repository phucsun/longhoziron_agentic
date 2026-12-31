"""Local STRATUS rollback task only. No mitigation shell or external providers."""
from pathlib import Path
import subprocess,uuid,tempfile,json,shlex,yaml
def run():
    from crewai import Crew,Process
    from stratus.crew import StratusCrew
    from stratus.agent.config import StratusAgentConfig
    from stratus.tools.kubectl.kubectl import KubeCtl
    from stratus.tools.mitigation.rollback_tool import RollbackCommand,RollbackNode
    from stratus.utils import _cleanup_kubernetes_yaml
    cfg=Path(__file__).resolve().parents[4]/'.venv-pc17/clean/research/round_04/codex_recovery/ident12/live.10Xve6dz/isolated.yaml'
    n='lh19-'+uuid.uuid4().hex[:12]
    k=['kubectl','--kubeconfig',str(cfg),'--context','kind-lhai-38480e55-0','--request-timeout=15s','-n',n]
    def call(*args):
        return subprocess.check_output(k+list(args),text=True)
    if call('get','nodes','-o','name').strip()!='node/lhai-38480e55-0-control-plane':raise ValueError()
    with tempfile.TemporaryDirectory() as d:
        config=StratusAgentConfig(namespace=n,output_dir=d,clear_replicaset=False,max_retry_attempts=1)
        s=StratusCrew(task_type='mitigation',config=config)
        agent=s.sre_rollback_agent()
        agent.max_iter=4
        agent.max_retry_limit=0
        task=s.sre_rollback_task()
        assert [t.name for t in task.tools]==['rollback_tool']
        crew=Crew(agents=[agent],tasks=[task],process=Process.sequential,verbose=False,cache=False)
        call('create','namespace',n)
        call('create','cm','demo','--from-literal=A=old','--from-literal=B=old')
        snapshot=Path(d)/'state.yaml'
        snapshot.write_text(_cleanup_kubernetes_yaml(call('get','cm','demo','-o','yaml')))
        def data():return json.loads(call('get','cm','demo','-o','json'))['data']
        call('patch','cm','demo','--type=merge','-p','{"data":{"A":"bad"}}')
        s.action_stack.push(RollbackNode('patch configmap demo',[RollbackCommand('file',str(snapshot))]))
        call('patch','cm','demo','--type=merge','-p','{"data":{"B":"legitimate"}}')
        calls=[]
        def apply_only(command,input_data=None):
            a=shlex.split(command)
            if len(a)!=4 or a[:3]!=['kubectl','apply','-f'] or calls:raise ValueError()
            obj,=filter(None,yaml.safe_load_all(Path(a[3]).read_text()))
            if obj!=yaml.safe_load(snapshot.read_text()):raise ValueError()
            proc=subprocess.run(k+['apply','-f',a[3]],text=True,capture_output=True)
            calls.append(proc.returncode)
            return proc
        KubeCtl.exec_command=staticmethod(apply_only)
        initial=data()
        try:crew.kickoff()
        finally:print('TASK_RESULT',json.dumps(dict(namespace=n,live=initial,end=data(),apply=calls,stack=len(s.action_stack.stack))))
