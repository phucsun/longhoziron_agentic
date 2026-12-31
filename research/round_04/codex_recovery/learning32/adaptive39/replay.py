"""Run original state writer on saved pre-GET bodies. This is not rollback execution."""
from evaluate import *
import tempfile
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
def run(folder):
    sizes=[]; durations=[]; total=0; times=[]; plans=[]
    for path in sorted(Path(folder).glob('*.json')):
        d=json.loads(path.read_text())
        log=d['log']
        n=0;mem={}
        with tempfile.TemporaryDirectory() as directory:
            for row in log:
                if row[0]!='before':continue
                obj=row[5]
                name=obj['metadata']['name']
                resource=obj['kind'].lower()+'s'
                raw=yaml.safe_dump(obj)
                KubeCtl.exec_command_result=lambda command:raw
                t=time.process_time_ns()
                result=_store_resource_state(None,str(Path(directory)/name),resource,name,d['ns'])
                durations.append((time.process_time_ns()-t)/1e6)
                txt=Path(result.content).read_text()
                n+=len(txt.encode())
                mem[name]=value(yaml.safe_load(txt))
        goal={r[3]['metadata']['name']:value(r[3]) for r in log if r[0]=='setup'}
        assert mem==goal
        total+=4
        sizes.append(n)
        times.append(next(r[-1] for r in log if r[0]=='list'))
        # every plan including nonempty residual misses from the one-GET method
        core=sum(r[-1] for r in log if r[0] in ('late','execute','verify'))
        plans.append((d['selected'],core,len(goal)))
    print(folder,'yaml',total,st.mean(sizes),sum(durations)/9,'list',round(st.median(times),3),round(max(times),3))
    for group in (True,False):
        cases=[c for sel,c,n in plans if sel==group]
        if cases:print('selected',group,len(cases),round(st.mean(cases),3),round(st.median(cases),3))
KubeCtl=SimpleNamespace()
for folder in ('dev','read','write'):run(folder)
