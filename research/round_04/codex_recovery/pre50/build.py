from pathlib import Path
D=Path(__file__).parent
s=(D.parent/'pre49/resume.py').read_text().replace('.pilot49','.pilot50').replace('lab49','lab50').replace('twin49','twin50').replace('26449','26450').replace('agent49','agent50')
s=s.replace("H=history()",'''from integration import SemanticRecovery
from effects import reverse
from stratus.tools.mitigation.rollback_tool import RollbackTool
src=(Path(__file__).parents[1]/'parent13/component.py').read_text()
exec(src[src.index('class Checked'):src.index('def patch_local')])
os.environ.update(SCR_CONTROLLER='observer',SCR_BLOCKING_AUDIT='1',STRATUS_MERGE_PRINCIPAL='writer')
H=history()''')
s=s.replace("if case=='opaque':write(ns,{'spec':{'minReadySeconds':10}},'merge-patch+json')","if case=='missing':write(ns,[command('replicas',4),command('minReadySeconds',9)])")
s=s.replace("if method=='field':","""if method=='owner':
        hist=[(True,spec(b),spec(w))]
        prev=spec(w)
        for e in events:
            if e['responseStatus']['code']==200 and e['user']['username']=='writer':
                after=spec(e['responseObject']);hist.append((False,prev,after));prev=after
        dest=reverse(hist,spec(l),uid(b),'owner',None)
        return compile_patch('ours',uid(b),rv(l),spec(l),dest,H),dest,[]
    if method=='field':
        if any(e['user']['username']=='unbound' for e in events):raise Unknown('missing identity')""")
s=s.replace('ctl=WriteHistoryRecovery(cfg)','''ctl=SemanticRecovery(cfg)
    original_records=ctl.records
    def mask(events):
        if case=='missing':
            for e in events:
                if e['user']['username']=='writer':e['user']['username']='unbound'
        return events
    ctl.records=lambda *args:mask(original_records(*args))
    ctl.offsets={id(node):ctl.cursor()}''')
s=s.replace("if case in ['probe','restart']:","if case=='controller':").replace("Path(__file__).parent/'replay.jsonl'","Path(__file__).parents[1]/'pre49/replay.jsonl'")
s=s.replace("if method=='original':","if method in ('original','checked'):").replace("            from stratus.tools.mitigation.rollback_tool import RollbackTool\n","")
s=s.replace('            RollbackTool.model_construct()._apply_yaml_deployment(yaml.safe_load(y))',"""            try:(Checked if method=='checked' else RollbackTool).model_construct()._apply_yaml_deployment(yaml.safe_load(y))
            except RuntimeError as ex:reason=str(ex)""")
s=s.replace("elif method=='ours48':","elif method=='semantic':").replace("records=raw(start)","records=mask(raw(start))")
s=s.replace("['original','ours48','three','field','semantic']","['original','checked','three','owner','field','semantic']").replace("'49'+case","'50'+case")
s=s.replace('if method==\'semantic\':ops,dest,proof=plan(b,l,aid,records)\n                    else:ops','ops')
s=s.replace('if case==\'missing\':write(ns,[command(\'replicas\',4),command(\'minReadySeconds\',9)])',"""if case=='missing':write(ns,[command('minReadySeconds',9)])""")
s=s.replace('row.update(case=case','row.update(changed=spec(pre)!=spec(post),case=case')
s=s.replace('minReadySeconds=5','minReadySeconds=7').replace("'minReadySeconds',10","'minReadySeconds',13").replace("'replicas',3","'replicas',5").replace("'replicas',2","'replicas',3")
(D/'live50.py').write_text(s)
