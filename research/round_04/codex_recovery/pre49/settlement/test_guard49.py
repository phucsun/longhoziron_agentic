"""Offline regression tests. Frozen #48 source, temporary ledgers, synthetic transport."""
import ast
import asyncio
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

def deny(event, args):
    if event == 'socket.connect':
        raise AssertionError('network denied')
sys.addaudithook(deny)
here = Path(__file__).resolve().parent
runtime = here.parents[4]/'.runtime48'
sys.path.insert(0, str(runtime))
from stratus.runtime_guardrails import PilotBatch, RequestLedger, BudgetExceeded
from guard49 import protect, _AfterSubmit

# Extract the exact frozen dispatch, error and finalize methods, excluding any
# orchestration dependencies, telemetry and environment loading.
def frozen_agent():
    source = ast.parse((runtime/'stratus/agent/aiopslab.py').read_text())
    cls = next(x for x in source.body if isinstance(x, ast.ClassDef) and x.name == 'StratusAgent_AIOpsLab')
    cls.bases = [ast.Name(id='Base', ctx=ast.Load())]
    cls.body = [x for x in cls.body if getattr(x, 'name', None) in ('get_action','_run','finalize')]
    for m in cls.body:
        m.decorator_list = []
    class Base:
        def run(self):
            self.callback()
        def finalize(self):
            self.complete = True
    ns = dict(Base=Base, print=lambda *a,**kwargs:None)
    exec(compile(ast.fix_missing_locations(ast.Module(body=[cls], type_ignores=[])), 'agent48','exec'),ns)
    agent_cls=ns[cls.name]
    a=agent_cls()
    a.generator=SimpleNamespace(send=lambda _:None)
    a.config=SimpleNamespace(max_runtime_sec=0.01)
    a.stop_event=threading.Event()
    a.prompt_semaphore=threading.Semaphore(0)
    a.command_semaphore=threading.Semaphore(0)
    a.agent_error=''
    return agent_cls,a

class FakeClient:
    def __init__(self,**kw): pass
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def post(self,*a,**kw):
        return self.dispatch()

class Regression(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.root=Path(td.name)
        self.enterContext(patch.dict(os.environ,STRATUS_EPISODE_ID='fixture',STRATUS_BATCH_LEDGER=str(self.root/'ledger.db')))
        self.enterContext(patch.dict(sys.modules,httpx=SimpleNamespace(Client=FakeClient,HTTPTransport=lambda **kwargs:None)))
        class Batch(PilotBatch):pass
        Batch.create()
        self.b=Batch(RequestLedger(self.root/'req.jsonl',300000,2))
        self.cls,self.a=frozen_agent()
        self.n=0
        self.started=threading.Event()
        self.release=threading.Event()
        self.addCleanup(self.release.set)
        def dispatch():
            self.n+=1
            self.started.set()
            if not self.release.wait(timeout=2):
                raise TimeoutError
            return SimpleNamespace(raise_for_status=lambda:None,json=lambda:dict(
                usage=dict(prompt_tokens=10,completion_tokens=3,total_tokens=13),
                choices=[dict(message=dict(content='x'))]))
        FakeClient.dispatch=staticmethod(dispatch)
    def call(self):
        return self.b.chat([dict(role='user',content='fixture')], 'stub')
    def action(self,text):
        self.a.command_message=text
        self.a.command_semaphore.release()
        self.assertEqual(asyncio.run(self.a.get_action('')),text)
    def launch(self):
        self.a.callback=self.call
        self.a.agent_thread=threading.Thread(target=self.a._run,daemon=True)
        self.a.agent_thread.start()
    def test_unprotected_reproduces_unsettled_window(self):
        self.action('```\nsubmit()\n```')
        self.launch()
        self.assertTrue(self.started.wait(1))
        self.a.finalize()
        self.assertTrue(self.a.agent_thread.is_alive())
        self.assertEqual(self.b.status()['by_state_count_nano_usd'],[('pending',1,self.b.maximum)])
        self.release.set()
        self.a.agent_thread.join(1)
    def test_tool_submit_closes_before_any_local_or_sql_reservation(self):
        with protect(type(self.b),self.cls):
            self.action('```\nget_traces()\n```')
            self.release.set()
            self.assertEqual(self.call(),'x')
            self.action('```\nsubmit()\n```')
            self.launch()
            self.a.agent_thread.join(1)
            self.a.finalize()
        self.assertEqual(self.a.agent_error,'')
        self.assertEqual(self.n,1)
        self.assertEqual(self.b.status()['by_state_count_nano_usd'],[('usage',1,8800)])
        self.assertFalse(list(self.root.glob('*.pending')))
        self.assertTrue(self.a.complete)
    def test_ongoing_response_is_settled_after_short_worker_join(self):
        with protect(type(self.b),self.cls,grace=1):
            self.launch()
            self.assertTrue(self.started.wait(1))
            self.a.finalize()
            self.assertTrue(self.a.agent_thread.is_alive())
            threading.Timer(0.05,self.release.set).start()
        self.assertEqual(self.b.status()['by_state_count_nano_usd'],[('usage',1,8800)])
        self.assertFalse(list(self.root.glob('*.pending')))
    def test_drain_timeout_retains_charge_and_blocks_after_close(self):
        with self.assertRaisesRegex(TimeoutError,'settlement incomplete'):
            with protect(type(self.b),self.cls,grace=0.01):
                self.launch()
                self.assertTrue(self.started.wait(1))
        self.assertEqual(self.b.status()['by_state_count_nano_usd'],[('pending',1,self.b.maximum)])
        with self.assertRaises(_AfterSubmit):
            self.call()
        self.release.set()
        self.a.agent_thread.join(1)
        self.assertEqual(self.n,1)
    def test_existing_reservation_blocks_completion(self):
        self.b.reserve('older')
        with self.assertRaisesRegex(RuntimeError, 'unsettled ledger'):
            with protect(type(self.b),self.cls):
                self.fail("admitted with unresolved reservation")
        self.assertEqual(self.b.status()['by_state_count_nano_usd'],[('pending',1,self.b.maximum)])

if __name__=='__main__': unittest.main(verbosity=2)
