"""No network. Inspect the exact production interlock with a fake provider."""
import os,sys,tempfile,json
from pathlib import Path
from unittest.mock import patch
import httpx
from stratus.runtime_guardrails import BudgetExceeded, PilotBatch, RequestLedger
def deny(event,args):
    if event=='socket.connect': raise RuntimeError('offline')
sys.addaudithook(deny)
with tempfile.TemporaryDirectory() as t:
    root=Path(t)
    output=root/'official-ours/out'
    output.mkdir(parents=True)
    os.environ.update(STRATUS_EPISODE_ID='official-ours',STRATUS_NAMESPACE='test-social-network',
        STRATUS_BATCH_LEDGER=str(root/'batch.db'),PILOT_OUTPUT=str(output))
    import production
    (output/'feed').write_text('nonempty')
    other=root/'official-original/out'
    other.mkdir(parents=True)
    (other/'initial.json').write_text('different')
    mock=[json.dumps(dict(spec=dict(ports=[dict(targetPort=9999)],selector={}))),
          json.dumps(dict(items=[dict(status=dict(containerStatuses=[dict(image='image',imageID='digest')]))]))]
    PilotBatch.create()
    b=PilotBatch(RequestLedger(output/'test.jsonl',100000,2))
    msg=[dict(role='user',content='x')]
    with patch('subprocess.check_output',side_effect=mock*2),patch('httpx.Client.post',return_value=httpx.Response(401,request=httpx.Request('POST','https://example.invalid'))) as post:
        try:b.chat(msg,'dummy')
        except RuntimeError as exc: assert 'unpaired' in str(exc)
        else:raise AssertionError
        assert not post.called
        (other/'initial.json').write_bytes((output/'initial.json').read_bytes())
        try:b.chat(msg,'dummy')
        except httpx.HTTPStatusError:pass
        else:raise AssertionError
        try:b.chat(msg,'dummy')
        except BudgetExceeded:pass
        else:raise AssertionError
        assert post.call_count==1 and PilotBatch.status()['remaining_nano_usd']==2000000000-PilotBatch.maximum
    print('unpaired blocked before transport, 401 retained, repeat blocked')
