"""Local tests only. Disable all socket connects before importing CrewAI."""
import os, sys, tempfile, json, multiprocessing
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from unittest.mock import patch
import httpx
from stratus.runtime_guardrails import RequestLedger, PilotBatch, BudgetExceeded, install_offline_mock_tokenizer

def offline(event,args):
    if event == "socket.connect":
        raise AssertionError("no network")
sys.addaudithook(offline)
install_offline_mock_tokenizer()
for suffix in ("AGENTS","TOOLS"):
    for key, value in dict(PROVIDER="openai",MODEL=PilotBatch.model,MAX_TOKENS="2048",
                           API_KEY="stub",URL="https://api.openai.com/v1",
                           TEMPERATURE="0",TOP_P="0.95",SEED="10").items():
        os.environ[key+"_"+suffix]=value
from stratus.llm_backends import init_backend as b

def refused(fn, exc=BudgetExceeded):
    try:
        fn()
    except exc:
        return
    raise AssertionError("expected refusal")

def worker(name):
    os.environ["STRATUS_EPISODE_ID"]=name
    return RequestLedger(root/name, 100000,2)

def crash():
    a=PilotBatch(worker("interrupted"))
    a.reserve("unsettled")
    os._exit(19)

def try_reserve(j):
    try:
        concurrent.reserve(str(j))
        return 1
    except BudgetExceeded:
        return 0

with tempfile.TemporaryDirectory() as d:
    root = Path(d)
    os.environ.pop("STRATUS_BATCH_LEDGER",None)
    refused(lambda:b.configure_runtime(worker("a")))
    os.environ["STRATUS_BATCH_LEDGER"]=str(root/"pilot.db")
    assert PilotBatch.batch_limit==8*10**9 and PilotBatch.limit==2*10**9
    PilotBatch.create()
    refused(PilotBatch.create, FileExistsError)
    b.configure_runtime(worker("a"))
    agent=b.get_llm_backend_for_agents()
    tool=b.get_llm_backend_for_tools()
    msg=[{"role":"user","content":"dummy"}]
    good=httpx.Response(200,request=httpx.Request("POST","https://example.invalid"),
         json=dict(choices=[dict(message=dict(content="ok"))],
                   usage=dict(prompt_tokens=10,completion_tokens=3,total_tokens=13)))
    unknown=httpx.Response(200,request=httpx.Request("POST","https://example.invalid"),
         json=dict(choices=[dict(message=dict(content="unknown"))]))
    with patch("httpx.Client.post",side_effect=[good,good,TimeoutError,good,unknown]) as post:
        assert agent.call(msg)=="ok" and tool.inference("system","x")=="ok"
        refused(lambda:agent.call(msg),TimeoutError)
        assert post.call_count==3
        assert agent.call(msg)=="ok"
        refused(lambda:tool.inference("sys","s"))
        assert post.call_count==5
        ids={c.kwargs["headers"]["X-Client-Request-Id"] for c in post.call_args_list}
        assert len(ids)==5
        assert all(c.kwargs["json"]["max_completion_tokens"]==2048 for c in post.call_args_list)
        assert PilotBatch.status()["remaining_nano_usd"]==PilotBatch.limit-3*8800-2*PilotBatch.maximum
        print("agent + tool + timeout + fresh retry + missing usage",PilotBatch.status())
    refused(lambda:b.PILOT.reserve(next(iter(ids))))
    refused(lambda:b.PILOT.settle(next(iter(ids)),None))
    refused(lambda:PilotBatch(worker("a")))
    child=multiprocessing.get_context("fork").Process(target=crash)
    child.start()
    child.join()
    assert child.exitcode==19
    refused(lambda:PilotBatch(worker("interrupted")))
    assert PilotBatch.status()["remaining_nano_usd"]==PilotBatch.limit-3*8800-3*PilotBatch.maximum
    b.configure_runtime(worker("b"))
    concurrent=b.PILOT
    expected=PilotBatch.status()["remaining_nano_usd"]//PilotBatch.maximum
    with ThreadPoolExecutor(max_workers=8) as pool:
        assert sum(pool.map(try_reserve,range(60)))==expected
    print("reopen + crash + duplicate + concurrent reservations",PilotBatch.status())
    with patch("httpx.Client.post") as post:
        refused(lambda:b.get_llm_backend_for_tools().inference("sys","z"))
        assert not post.called
    refused(lambda:PilotBatch(RequestLedger(root/"x",100000,8)))
    print("insufficient funds blocked before transport, cap increase rejected")
    with concurrent._db() as db:
        last=db.execute("SELECT id FROM calls WHERE episode='b' AND state='pending' LIMIT 1").fetchone()[0]
    prompt=PilotBatch.status()["remaining_nano_usd"]//400-4
    concurrent.settle(last, dict(prompt_tokens=prompt,completion_tokens=1,total_tokens=prompt+1))
    assert PilotBatch.status()["remaining_nano_usd"]==PilotBatch.maximum
    concurrent.reserve("final")
    concurrent.settle("final",None)
    b.configure_runtime(worker("reopened"))
    assert not PilotBatch.status()["remaining_nano_usd"]
    with patch("httpx.Client.post") as post:
        refused(lambda:b.get_llm_backend_for_agents().call(msg))
        assert not post.called
    print("exact exhaustion + new worker blocked",PilotBatch.status())
