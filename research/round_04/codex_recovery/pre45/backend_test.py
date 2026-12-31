import tempfile,os,sys
from pathlib import Path
from unittest.mock import patch
from types import SimpleNamespace as N
from stratus.runtime_guardrails import RequestLedger,BudgetExceeded,install_offline_mock_tokenizer
install_offline_mock_tokenizer()
def offline(event,args):
    if event=='socket.connect':raise RuntimeError('offline')
sys.addaudithook(offline)
for suffix in ("AGENTS","TOOLS"):
    for key in ("PROVIDER","MODEL","API_KEY","URL"):os.environ[key+"_"+suffix]="stub"
from stratus.llm_backends import init_backend as b
from stratus.llm_backends.litellm_backend import LiteLLMBackend
with tempfile.TemporaryDirectory() as d,patch('stratus.runtime_guardrails._rates',return_value=(.001,.002)):
    p=Path(d)/'requests'
    l=RequestLedger(p,1000,1)
    b.configure_runtime(ledger=l,mock_llm=False)
    assert not b.MOCK_LLM
    tool=LiteLLMBackend('stub','local','','',None,1,1,0,'','',0,10,request_ledger=l)
    a=N(model='stub/local',max_tokens=10,timeout=7,kwargs={})
    for key in 'temperature top_p n stop presence_penalty frequency_penalty logit_bias response_format seed logprobs top_logprobs base_url api_version api_key'.split():setattr(a,key,None)
    agent=b._instrument_agent_llm(a)
    for fn in [lambda:agent.call([dict(role='user',content='x')]),lambda:tool.inference('sys','input')]:
        with patch('litellm.completion',side_effect=TimeoutError('offline test')) as call:
            try:fn()
            except TimeoutError:pass
            else:raise AssertionError
            assert call.call_count==1 and call.call_args.kwargs['num_retries']==0 and call.call_args.kwargs['timeout']>0
            print('timeout',call.call_args.kwargs['timeout'],'calls',call.call_count,'tokens',l.tokens)
    assert len(p.read_text().splitlines())==2
    cap=RequestLedger(p,1,0)
    b.configure_runtime(ledger=cap,mock_llm=False)
    with patch('litellm.completion') as call:
        try:agent.call([dict(role='user',content='x')])
        except BudgetExceeded:pass
        else:raise AssertionError
        assert not call.called
    print('resume lower cap blocked before transport')
