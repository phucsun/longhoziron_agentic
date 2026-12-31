import sys,ast,tempfile,subprocess,threading,select,contextlib,io,json,os
from pathlib import Path
from stratus import runtime_guardrails as g
from unittest.mock import patch
src=Path('/tmp/lhai45/a/lab/aiopslab/observer/trace_api.py')
tree=ast.parse(src.read_text())
cl=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='TraceAPI')
cl.body=[m for m in cl.body if getattr(m,'name','') in ('print_output','stop_port_forward')]
exec(compile(ast.Module(body=[cl],type_ignores=[]),str(src),'exec'))
errors=[]
threading.excepthook=lambda x:errors.append(x.exc_value)
for i in range(40):
    o=TraceAPI()
    p=o.port_forward_process=subprocess.Popen(['sh','-c','echo READY; exec sleep 2'],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    o.stop_event=threading.Event()
    o.output_threads=[threading.Thread(target=o.print_output,args=(s,p,o.stop_event)) for s in (p.stdout,p.stderr)]
    with contextlib.redirect_stdout(io.StringIO()) as f:
        for t in o.output_threads:t.start()
        if i%2:threading.Event().wait(.025)
        o.stop_port_forward()
    if i%2:assert 'READY' in f.getvalue()
    assert not errors and p.poll() is not None and not o.output_threads
print('40 observer cycles OK')
with tempfile.TemporaryDirectory() as d,patch.object(g,'_rates',return_value=(.01,.02)):
    path=Path(d)/'budget'
    l=g.RequestLedger(path,20,.21)
    msg=[dict(role='user',content='a')]
    try:l.begin('stub',msg,7)
    except g.BudgetExceeded:pass
    else:raise AssertionError
    a=l.begin('stub',msg,6)
    l.finish(a,'ok',dict(prompt_tokens=9,completion_tokens=6,total_tokens=15))
    assert l.tokens==15 and abs(l.usd-.21)<1e-8
    try:l.begin('stub',msg,1)
    except g.BudgetExceeded:pass
    else:raise AssertionError
    print('in-process accounting and guard OK, charged',l.tokens,l.usd)
    l=g.RequestLedger(path,20,.21)
    print('resume',l.tokens,l.usd)
    try:l.begin('stub',msg,1)
    except g.BudgetExceeded:print('resume blocked')
    else:print('FAIL resume allows overrun')
    second=g.RequestLedger(Path(d)/'lost',20,.21)
    r=second.begin('stub',msg,6)
    again=g.RequestLedger(Path(d)/'lost',20,.21)
    try:again.begin('stub',msg,1)
    except g.BudgetExceeded:print('pending reservation blocks duplicate spend')
    else:raise AssertionError
    second.finish(r,None,None,error='timeout')
    saved=g.RequestLedger(Path(d)/'lost',20,.21)
    assert saved.tokens==15 and abs(saved.usd-.21)<1e-8
    print('timeout full reservation charged')
    try:saved.finish(r,None,None)
    except g.BudgetExceeded:print('duplicate finish blocked')
    else:raise AssertionError
