"""Run upstream agent and orchestrator with local inference and an isolated kubeconfig."""
import os,sys,threading,subprocess,json,time,shlex,asyncio,traceback
from pathlib import Path
here=Path(__file__).resolve().parent
base=here.parents[3]/'.venv-pc17/official21'
out=Path.cwd()
index=int(sys.argv[1])
assert index in (2,3,5)
suffix='ours'+str(index)
assert out.parent==base and os.environ['KUBECONFIG']==str(base/(suffix+'.kube'))
assert subprocess.check_output(['kubectl','config','current-context'],text=True).strip()=='kind-stratus21'+suffix
sys.path[:0]=[str(base/'source/src'),str(base/'lab'),str(here.parent/'audit19')]
sys.path.insert(0,str(here))
import bridge22 as bridge
task=json.loads((here/'inventory.json').read_text())['aiopslab'][index-1]['id']
os.environ.update(BENCHMARK='AIOpsLab',TASK_NAME=task,OUTPUT_DIRECTORY=str(out/'output'),
 OTEL_SDK_DISABLED='true',WANDB_MODE='disabled',USE_WANDB='false',PYTHON_DOTENV_DISABLED='1',
 LITELLM_LOCAL_MODEL_COST_MAP='True',HF_HUB_OFFLINE='1',NO_PROXY='*',DO_NOT_TRACK='1')
for role in ('TOOLS','AGENTS'):
    for k,v in dict(PROVIDER='openai',URL='http://127.0.0.1:11460/v1',MODEL=bridge.MODEL,
                    API_KEY='local-placeholder',MAX_TOKENS='256',SEED='10',TEMPERATURE='0',
                    TOP_P='1',REASONING_EFFORT='',THINKING='',API_VERSION='').items():
        os.environ[k+'_'+role]=v
def guard(ev,args):
    if ev=='socket.connect' and isinstance(args[1],tuple) and args[1][0] not in ('127.0.0.1','::1'):
        raise PermissionError('local inference only')
sys.addaudithook(guard)
def event(kind,**kw):
    with open('events.jsonl','a') as f:
        print(json.dumps(dict(time=time.time(),kind=kind,**kw),default=str),file=f,flush=True)
def usage(*args,**kw):
    if args[0]=='local':event('llm',**args[2])
    elif args[0]=='request_bytes':event('request',size=args[1])
bridge.print=usage
from aiopslab.orchestrator import Orchestrator
from stratus.agent.aiopslab import StratusAgent_AIOpsLab
from stratus.tools.oracle.workload import WorkloadOracle
from stratus.tools.kubectl.nl2kubectl import NL2KubectlCustomTool
from stratus.tools.mitigation.rollback_tool import RollbackTool
from crewai.agents.crew_agent_executor import CrewAgentExecutor
from crewai.llm import LLM
orig=NL2KubectlCustomTool._generate_kubectl_command
def generate(self,*args,**kw):
    cmd=orig(self,*args,**kw)
    v=shlex.split(cmd)
    ns=self.config.namespace
    if len(v)<3 or v[0]!='kubectl' or v[1] not in ('get','describe','logs','patch','scale','rollout','set','top') or not ns:
        return 'Rejected'
    if any(t in cmd for t in ('\n','`','$',';','|','&','>','<','--kubeconfig','--context','--server','--raw','--as','--token','--all-namespaces','--file','--patch-file','--output-directory','--template','-A','secret','-f ')):
        return 'Rejected'
    if not ('-n '+ns in cmd or '--namespace='+ns in cmd or '--namespace '+ns in cmd):
        return 'Rejected'
    return shlex.join(v)
NL2KubectlCustomTool._generate_kubectl_command=generate
rollback=RollbackTool._run
def undo(self,*a,**kw):
    event('rollback',depth=len(self.action_stack.stack))
    return rollback(self,*a,**kw)
RollbackTool._run=undo
import ours22
ours22.install(NL2KubectlCustomTool,RollbackTool,event)
local=threading.local()
invoke=CrewAgentExecutor.invoke
send=LLM.call
class IterationLimit(RuntimeError):pass
def run_executor(self,*a,**kw):
    local.executor=self
    event('task',role=self.agent.role,limit=self.max_iter)
    try:return invoke(self,*a,**kw)
    except IterationLimit:
        event('limit',role=self.agent.role,iterations=self.iterations)
        return {'output':'Iteration limit reached.'}
    finally:local.executor=None
def limited(self,*a,**kw):
    e=getattr(local,'executor',None)
    if e and e.iterations>=e.max_iter:raise IterationLimit('hard iteration cap')
    return send(self,*a,**kw)
CrewAgentExecutor.invoke=run_executor
LLM.call=limited
tool=CrewAgentExecutor._execute_tool_and_check_finality
def instrument(self,action):
    event('tool',name=action.tool)
    return tool(self,action)
CrewAgentExecutor._execute_tool_and_check_finality=instrument
def fail(args):
    traceback.print_exception(args.exc_value)
    event('thread_failure',error=str(args.exc_value))
    if args.thread is not getattr(globals().get('agent'),'agent_thread',None):return
    args.thread.failed=True
    agent.command_semaphore.release()

threading.excepthook=fail
original_action=StratusAgent_AIOpsLab.get_action
async def guarded_action(self,*args,**kwargs):
    response=await original_action(self,*args,**kwargs)
    if getattr(self.agent_thread,'failed',False):raise RuntimeError('agent worker failed')
    return response
StratusAgent_AIOpsLab.get_action=guarded_action
with bridge.server() as srv:
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    event('setup',task=task,method='Ours')
    o=Orchestrator()
    o.agent_name='StratusAgent_AIOpsLab'
    desc,_,_=o.init_problem(task)
    event('initialized')
    problem_type=type(o.session.problem)
    original_eval=problem_type.eval
    def observe_eval(self,*args,**kwargs):
        scores=original_eval(self,*args,**kwargs)
        event('evaluated',scores=scores)
        return scores
    problem_type.eval=observe_eval
    agent=StratusAgent_AIOpsLab(problem_desc=desc,task_type='mitigation',extra_oracles=[WorkloadOracle(o.session.problem.app)])
    o.register_agent(agent,name=o.agent_name)
    agent.run()
    result=asyncio.run(o.start_problem(max_steps=30))
    event('official',results=result['results'],state=str(result['final_state']))
    agent.finalize()
    event('finished')
