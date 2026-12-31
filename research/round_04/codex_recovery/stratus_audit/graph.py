import ast,json,hashlib
from pathlib import Path
R=Path('../../').resolve()
S=R/'supporting/stratus/src'
files=sorted(p for p in R.rglob('*.py') if S not in p.parents and Path.cwd() not in p.parents and '.venv' not in p.parts)
graph={};bad=[];hits=[]
for p in files:
 s=p.read_text()
 try:t=ast.parse(s)
 except SyntaxError:bad.append(str(p));continue
 a={n.module or '' for n in ast.walk(t) if isinstance(n,ast.ImportFrom)}
 a.update(k.name for n in ast.walk(t) if isinstance(n,ast.Import) for k in n.names)
 graph[str(p.relative_to(R))]=sorted(a)
 if any(k.split('.')[0]=='stratus' for k in a) or any(k in s for k in ('action_stack.py','rollback_tool.py','nl2kubectl.py','test_agent.sh','src/stratus','stratus/src')):hits.append(str(p))
print(len(graph),bad,hits)
Path('imports.json').write_text(json.dumps(graph,indent=1))
Path('snapshot.sha').write_text(''.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+str(p)+'\n' for p in sorted(S.rglob('*')) if p.is_file()))
