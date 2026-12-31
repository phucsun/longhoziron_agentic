"""Separate operational check only for stack pilots that exceeded their iteration budget.
Keep the original files. Never replay a valid run or substitute this for the first pilot.
"""
import json
from pathlib import Path
import sys

here=Path(__file__).resolve().parent
arm=sys.argv[1]
assert arm in ['original','checked','direct','full']
raw=json.loads((here/'agent'/f'{arm}.json').read_text())
# More than 12 responses across 3 tasks is sufficient evidence of a breach here.
assert len(raw['usage']) > 12 and raw['arm']==arm
source=(here/'crew20.py').read_text()
prefix,main=source.split("if __name__ == '__main__':")
assert prefix.count("here/'agent'/")==1
exec(compile(prefix.replace("here/'agent'/","here/'bounded'/").replace(
    "record['tasks']=","record['calls_by_role']=calls.copy()\n            record['tasks']="),
    str(here/'crew20.py'),'exec'))
from crewai.agents.crew_agent_executor import CrewAgentExecutor
from crewai.llm import LLM
calls={}
active=None
invoke=CrewAgentExecutor.invoke
send=LLM.call

class IterationLimit(Exception):
    pass

def task_invoke(self,*args,**kwargs):
    global active
    assert active is None and self.max_iter==4
    active=self.agent.role
    try:
        return invoke(self,*args,**kwargs)
    finally:
        active=None

def limited(self,*args,**kwargs):
    if active is None or calls.get(active,0)>=4:
        raise IterationLimit('no fifth iteration')
    calls[active]=calls.get(active,0)+1
    return send(self,*args,**kwargs)

CrewAgentExecutor.invoke=task_invoke
LLM.call=limited
exec(compile("if __name__ == '__main__':"+main,str(here/'crew20.py'),'exec'))
