"""Run original state writer on saved pre-GET bodies. This is not rollback execution."""
from baseline import *
import ast,logging,yaml
from types import SimpleNamespace
logger=logging.getLogger('replay')
root=Path('../../../supporting/stratus/src/src/stratus')
def extract(src,kind,name):
    obj,=[n for n in ast.walk(ast.parse((root/src).read_text())) if isinstance(n,kind) and n.name==name]
    exec(compile(ast.Module(body=[obj],type_ignores=[]),src,'exec'),globals())
from dataclasses import dataclass
extract('tools/mitigation/rollback_tool.py',ast.ClassDef,'RollbackCommand')
extract('utils.py',ast.FunctionDef,'_cleanup_kubernetes_yaml')
extract('tools/kubectl/nl2kubectl.py',ast.FunctionDef,'_store_resource_state')
enc=tokens()
with tempfile.TemporaryDirectory() as directory:
 for x,d,g in examples():
    files=[]
    duration=0
    for r in of(d,'before'):
        resource,key=r[2].split('/')
        raw=yaml.safe_dump(r[5])
        KubeCtl=SimpleNamespace(exec_command_result=lambda command:raw)
        start=time.process_time_ns()
        result=_store_resource_state(None,str(Path(directory)/key),resource,key,r[5]['metadata']['namespace'])
        duration+=(time.process_time_ns()-start)/1000
        files.append(Path(result.content).read_text())
    a,b=map(yaml.safe_load,files)
    rec=a['data']['mode'],int(b['spec']['hard']['configmaps']),contract()
    print(x,sum(len(z.encode()) for z in files),sum(len(enc.encode_ordinary(z)) for z in files),round(duration,1),sum(plan(state(d),rec,k)==t for k,t in g.items()))
