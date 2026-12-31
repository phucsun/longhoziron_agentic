"""No paid API, strict loopback, use the recorded #45 outputs only."""
import json,sys,httpx,os
from unittest.mock import patch
def offline(event,args):
    if event=='socket.connect' and isinstance(args[1],tuple) and args[1][0] not in ('localhost','::1','127.0.0.1'):
        raise PermissionError('offline rehearsal')
sys.addaudithook(offline)
from stratus.runtime_guardrails import install_offline_mock_tokenizer
install_offline_mock_tokenizer()
from production import launch as run
answers=iter(json.loads(x)['output'] for x in open('/tmp/lhai45/a/try2/llm_requests.jsonl'))
def canned(*args,**kwargs):
    assert kwargs['headers']['Authorization']=='Bearer stub'
    return httpx.Response(200,request=httpx.Request('POST','https://example.invalid'),json=dict(choices=[dict(message=dict(content=next(answers)))],usage=dict(prompt_tokens=10,completion_tokens=3,total_tokens=13)))
with patch('httpx.Client.post',side_effect=canned):
    run()
