from record import finish
from pathlib import Path
from tempfile import TemporaryDirectory
from stratus.runtime_guardrails import RequestLedger,BudgetExceeded
from tokens48 import estimate
import json
m=[dict(role='user',content='list pods')]
extra={'tools':[dict(type='function',function={'name':'first','parameters':{'type':'object'}})]}
with TemporaryDirectory() as tmp:
 p=Path(tmp)
 model='openai/gpt-4.1-mini-2025-04-14'
 l=RequestLedger(p/'r',estimate(m,extra)+16,2)
 try: l.begin(model,m,2048,extra)
 except BudgetExceeded: pass
 else: raise AssertionError
 assert estimate(m,extra)>estimate(m)
 l=RequestLedger(p/'t',estimate(m,extra)+16+32,2)
 assert l.begin(model,m,2048,extra)['max_output_tokens']==32
 print('token exhaustion, tools and output reservation passed')
 sid='0'*36
 for msg,code,reason in [('RBAC mismatch',1,'rbac_setup_error'),('max-tokens budget exhausted',1,'token_limit'),('insufficient remaining batch budget',1,'financial_limit'),('',124,'timeout'),('',1,'infrastructure_error'),('',0,'missing_evaluator')]:
    (p/'episode.log').write_text('Session ID: '+sid+'\n'+msg)
    r=finish(p,code)
    assert r['success'] is None and r['reason']==reason
    print(reason,'ok')
 for score in [True,False]:
    path=p/'lab/aiopslab/data/results'
    path.mkdir(parents=True,exist_ok=True)
    (path/(sid+'.json')).write_text(json.dumps(dict(session_id=sid,problem_id='k8s_target_port-misconfig-mitigation-1',results={'success':score})))
    assert finish(p,0)['success'] is score
 print('submission scoring true/false passed')
 (path/(sid+'.json')).write_text('{')
 assert finish(p,1)['success'] is None
 print('partial evaluator yields terminal without score')
