"""Test two actual STRATUS backend factories. No model-generated command is executed."""
import sys,os,threading,tempfile,ipaddress
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from local_bridge import MODEL,server
denied=[]
def guard(ev,args):
    if ev=='socket.connect' and isinstance(args[1],tuple) and args[1][:2]!=('127.0.0.1',11460):
        denied.append(ev)
        raise PermissionError('local provider only')
    if ev=='socket.getaddrinfo' and args[0] not in ('localhost','127.0.0.1',None):
        denied.append(ev)
        raise PermissionError('local DNS only')
sys.addaudithook(guard)
os.environ.update(OTEL_SDK_DISABLED='true',WANDB_MODE='disabled',LITELLM_LOCAL_MODEL_COST_MAP='True',
                  DO_NOT_TRACK='1',BENCHMARK='AIOpsLab',KUBECONFIG='/dev/null',PYTHON_DOTENV_DISABLED='1',
                  HF_HUB_OFFLINE='1',NO_PROXY='127.0.0.1,localhost')
for role in ['TOOLS','AGENTS']:
    for k,v in dict(PROVIDER='openai',URL='http://127.0.0.1:11460/v1',MODEL=MODEL,
                    API_KEY='local-placeholder',MAX_TOKENS=('256' if '--agent' in sys.argv else '80'),SEED='10',TEMPERATURE='0',
                    TOP_P='1',REASONING_EFFORT='',THINKING='',API_VERSION='').items():
        os.environ[k+'_'+role]=v
from stratus.llm_backends.init_backend import get_llm_backend_for_agents,get_llm_backend_for_tools
try:
    import stratus.crew
    print('crew import ok')
except Exception as e:
    print('crew import failed',type(e).__name__,str(e)[:180])
with server() as srv:
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    try:
        if sys.argv[1:]==['--agent']:
            from one_task import run
            run()
            sys.exit(0)
        agent=get_llm_backend_for_agents()
        tool=get_llm_backend_for_tools()
        for i in range(5):
            question='Return just the current value of key A. ConfigMap data: A=v'+str(i)+', B=x.'
            a=agent.call([{'role':'user','content':question}])
            b=tool.inference('Only the value.',question)
            print('pair',i,repr(a),repr(b),flush=True)
            assert a.strip()==b.strip()=='v'+str(i)
    finally:
        print('blocked socket/DNS events',len(denied))
        srv.shutdown()
