"""Single-use local STRATUS pilot. Run with crew20.sh, one process per arm."""
import json
import os
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import threading
import yaml

here = Path(__file__).resolve().parent
sys.path[:0] = [str(here),str(here.parent/'audit19')]
import local_bridge as bridge
from run import build
import learner20

def guard(event,args):
    if event == 'socket.connect' and isinstance(args[1],tuple) and args[1][:2]!=('127.0.0.1',11460):
        raise PermissionError('only the local bridge')
    if event == 'socket.getaddrinfo' and args[0] not in ('localhost','127.0.0.1',None):
        raise PermissionError('no external DNS')

sys.addaudithook(guard)
os.environ.update(OTEL_SDK_DISABLED='true',WANDB_MODE='disabled',LITELLM_LOCAL_MODEL_COST_MAP='True',
                  DO_NOT_TRACK='1',BENCHMARK='AIOpsLab',KUBECONFIG='/dev/null',PYTHON_DOTENV_DISABLED='1',
                  HF_HUB_OFFLINE='1',NO_PROXY='127.0.0.1,localhost')
for role in ('TOOLS','AGENTS'):
    for k,v in dict(PROVIDER='openai',URL='http://127.0.0.1:11460/v1',MODEL=bridge.MODEL,
                    API_KEY='local-placeholder',MAX_TOKENS='256',SEED='10',TEMPERATURE='0',
                    TOP_P='1',REASONING_EFFORT='',THINKING='',API_VERSION='').items():
        os.environ[k+'_'+role]=v

from stratus.crew import StratusCrew, ActionStack, RollbackTool, NL2KubectlCustomTool
from stratus.agent.config import StratusAgentConfig
from stratus.tools.kubectl.kubectl import KubeCtl
from stratus.tools.mitigation.rollback_tool import RollbackCommand, RollbackNode
from stratus.utils import _cleanup_kubernetes_yaml

def setup(d):
    build(d)
    # Use the real stack and tools. Do not import the #17 stub module loader.
    path = d/'runtime.py'
    code = path.read_text()
    path.write_text(code[:code.index('src=base')]+'ns={}\n'+code[code.index('cfg=base'):])
    sys.path.insert(0,str(d))
    import experiment, runtime, policy
    runtime.ns['ActionStack'] = ActionStack
    config = StratusAgentConfig(namespace='preflight',output_dir=str(d),clear_replicaset=False,
                               max_retry_attempts=1,validate_rollback=False)
    s = StratusCrew(task_type='mitigation',config=config)
    crew = s.crew()
    crew.cache = False
    assert len(crew.tasks)==len(crew.agents)==3 and [t.name for t in crew.tasks[0].tools]==['rollback_tool']
    for a in crew.agents:
        a.max_iter = 4
        a.max_retry_limit = 0
        assert not a.allow_delegation and not a.tools
    return experiment,runtime,policy,config,s,crew

def pilot(d,arm):
    experiment,rt,policy,cfg,s,crew = setup(d)
    if arm=='check':
        print('PREFLIGHT',[[type(t).__name__ for t in task.tools] for task in crew.tasks])
        return
    assert arm in ['original','checked','direct','full']
    tags=json.loads(subprocess.check_output(['curl.exe','-q','-fsS','--noproxy','*','--max-time','4',
                                            'http://127.0.0.1:11459/api/tags']))
    assert any(m['name']==bridge.MODEL and m['digest']=='56671c2ab9385f9cfcb404638e32cd62d88e3501d44822208363c010179a3c90' for m in tags['models'])
    out=here/'agent'/f'{arm}.json'
    # Exclusive reservation prevents automatic repetition after a partial run.
    with out.open('x') as f:
        record = dict(arm=arm,model=bridge.MODEL,tools=[],usage=[],apply=[],completed=False,trace={})
        def usage(*args,**kwargs):
            if args and args[0]=='local':
                record['usage'].append(args[2])
        bridge.print = usage
        session = rt.Session()
        cfg.namespace = session.space
        record['namespace'] = session.space
        assert session.stack is s.action_stack
        session.call('create','cm','demo','--from-literal=A=old','--from-literal=B=old')
        session.previous = {n:rt.pod_id(p) for n,p in session.inventory()[1].items()}
        session.before = session.source()
        snapshot = d/'state.yaml'
        snapshot.write_text(_cleanup_kubernetes_yaml(session.call('get','cm','demo','-o','yaml')))
        def write(data):
            session.call('patch','cm','demo','--type=merge','-p',json.dumps({'data':data}))
        write({'A':'bad'})
        session.post = session.source()
        s.action_stack.push(RollbackNode('patch configmap demo',[RollbackCommand('file',str(snapshot))]))
        write({'B':'legitimate'})
        experiment.create(session,[('worker','A','env')])
        def state():
            dep,pods = session.inventory()
            p = pods['worker']
            return dict(data=session.source()['data'],active=session.value(p),identity=rt.pod_id(p),
                        deployment=dep['worker']['metadata']['uid'])
        record['initial'] = state()
        assert record['initial']['active']=='bad'
        def apply_only(command,input_data=None):
            cmd = shlex.split(command)
            if arm not in ('original','checked') or record['apply'] or len(cmd)!=4 or cmd[:3]!=['kubectl','apply','-f']:
                raise PermissionError()
            obj, = filter(None,yaml.safe_load_all(Path(cmd[3]).read_text()))
            if obj != yaml.safe_load(snapshot.read_text()):
                raise PermissionError()
            proc=session.call('apply','-f',cmd[3],check=False)
            record['apply'].append(proc.returncode)
            if arm=='checked':
                proc.check_returncode()
            return proc
        KubeCtl.exec_command = staticmethod(apply_only)
        original = RollbackTool._run
        history = learner20.train() if arm=='full' else []
        def decide(b,p,l,rs,read,*unused):
            return learner20.choose(policy,b,p,l,rs,lambda names:{n:read(n) for n in names},
                                    arm,history,record['trace'])
        rt.decide = decide
        def rollback(tool,argument):
            record['tools'].append('rollback')
            node=s.action_stack.peek()
            if node is None:
                return 'No more actions to rollback.'
            if arm in ('original','checked'):
                result = original(tool,argument)
                if arm=='checked' and record['apply']!=[0]:
                    if s.action_stack.peek() is not node:
                        s.action_stack.push(node)
                    return 'Rollback failed.'
                return result
            if 'decision' in session.log:
                return 'Rollback failed.'
            session.repair('direct')
            return ('Rolled back the previous command: patch configmap demo'
                    if session.log.get('certificate') else 'Rollback failed.')
        RollbackTool._run = rollback
        def observe(tool,*args,**kwargs):
            record['tools'].append('observe')
            x=state()
            return json.dumps(dict(source=x['data'],worker=x['active']))
        def unavailable(tool,*args,**kwargs):
            record['tools'].append(tool.name)
            return 'No benchmark generator attached. No trace, log or submission available.'
        for task in crew.tasks[1:]:
            for tool in task.tools:
                assert not isinstance(tool,RollbackTool)
                type(tool)._run = observe if isinstance(tool,NL2KubectlCustomTool) else unavailable
        try:
            result=crew.kickoff(inputs=dict(namespace=session.space,
                problem_desc='Check the demo ConfigMap and worker startup value after the last failed mitigation.',
                previous_run='The previous change to A failed. Preserve the independent update of B.'))
            record['completed']=len(result.tasks_output)==3
        except Exception as e:
            record['failure']=type(e).__name__
        finally:
            record['tasks']=[task.output is not None for task in crew.tasks]
            record['tokens']=sum(u['total_tokens'] for u in record['usage'])
            record['stack']=len(s.action_stack.stack)
            record['final']=state()
            x=record['final']
            record['objective']=(x['data']=={'A':'old','B':'legitimate'} and x['active']=='old'
                                 and x['deployment']==record['initial']['deployment'])
            record['runtime']=session.log
            json.dump(record,f)
            f.flush()
            session.call('scale','deployment','worker','--current-replicas=1','--replicas=0')
            print('PILOT',arm,record['completed'],record['objective'],record['tools'],record['tokens'])

if __name__ == '__main__':
    with tempfile.TemporaryDirectory(dir=here.parent) as tmp:
        if sys.argv[1]=='check':
            pilot(Path(tmp),'check')
        else:
            with bridge.server() as srv:
                threading.Thread(target=srv.serve_forever,daemon=True).start()
                try:
                    pilot(Path(tmp),sys.argv[1])
                finally:
                    srv.shutdown()
