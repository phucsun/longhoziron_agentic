"""Offline source provenance. Never construct a task (constructors can mutate a cluster)."""
import ast, hashlib, json, re, subprocess
from pathlib import Path
import yaml

here=Path(__file__).resolve().parent
root=here.parents[3]/'.venv-pc17/official21'
def rev(name):
    return subprocess.check_output(['git','-C',root/name,'rev-parse','HEAD'],text=True).strip()
repos={name:rev(name) for name in ('source','lab','lab/aiopslab-applications','ibm')}
assert [v[:7] for v in repos.values()]==['4fc9a5b','0693e14','5221ef9','3cdaa5d']
paper=(here.parents[1]/'supporting/stratus/paper.txt').read_text()
ids=re.findall(r'^[\w-]+-mitigation-\d+$',paper.split('Table 9: Detailed results')[1].split('Average')[0],re.M)
tasks=yaml.safe_load((root/'source/eval/eval_tasks.yaml').read_text())['mitigation']
tree=root/'lab/aiopslab/orchestrator/problems'
registry=ast.parse((tree/'registry.py').read_text())
lookup={k.value:ast.unparse(v) for d in ast.walk(registry) if isinstance(d,ast.Dict)
        for k,v in zip(d.keys,d.values) if isinstance(k,ast.Constant) and '-mitigation-' in str(k.value)}
assert len(ids)==len(set(tasks))==13 and set(ids)==set(tasks)==set(lookup)
classes={}
for file in tree.rglob('*.py'):
    code=file.read_text()
    for c in ast.parse(code).body:
        if isinstance(c,ast.ClassDef) and c.name.endswith('Mitigation'):
            ev,=[m for m in c.body if getattr(m,'name',None)=='eval']
            classes[c.name]=[str(file.relative_to(tree)),ev.lineno,hashlib.sha256(ast.get_source_segment(code,ev).encode()).hexdigest()]
rows=[]
for task in tasks:
    cls,=[c for c in classes if c in lookup[task]]
    file,line,digest=classes[cls]
    rows.append(dict(id=task,table9=ids.index(task)+1,factory=lookup[task],eval_file=file,line=line,eval_sha256_lf=digest))
print(json.dumps(dict(revisions= repos,aiopslab=rows,itbench_paper_ids=None,episodes=[],status="cluster bootstrap blocked"),indent=2))
