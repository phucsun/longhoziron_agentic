"""Paid transport interlock, runs in the isolated episode before STRATUS."""
import os,json,sys,subprocess
from pathlib import Path
from stratus.runtime_guardrails import PilotBatch,BudgetExceeded
assert PilotBatch.limit==2000000000 and PilotBatch.batch_limit==8000000000
assert not any('mock' in x.lower() for x in sys.argv[1:])
episode=os.environ['STRATUS_EPISODE_ID']
output=Path(os.environ['PILOT_OUTPUT'])
ns=os.environ['STRATUS_NAMESPACE']
def environment():
    def get(*args):
        return json.loads(subprocess.check_output(['kubectl','-n',ns,'get',*args,'-o','json'],timeout=20))
    service=get('service','user-service')['spec']
    if service['ports'][0]['targetPort']!=9999: raise RuntimeError('fault missing')
    images=sorted({(c['image'],c['imageID']) for p in get('pods')['items'] for c in p['status'].get('containerStatuses',[])})
    if not images or any(not i for _,i in images): raise RuntimeError('no running images')
    data=json.dumps(dict(images=images,ports=service['ports'],selector=service['selector']),sort_keys=True)
    (output/'initial.json').write_text(data)
    if episode.endswith('-ours'):
        other=output.parents[1]/(episode[:-4]+'original')/'out'/'initial.json'
        if other.read_text()!=data: raise RuntimeError('unpaired initial state or images')
    if not (output/'feed').stat().st_size: raise RuntimeError('audit feed empty')
checked=False
reserve=PilotBatch.reserve
def guard(self,rid):
    global checked
    if not checked:
        environment()
        checked=True
    with self._db() as db:
        if db.execute("SELECT 1 FROM calls WHERE state='uncertain' LIMIT 1").fetchone():
            raise BudgetExceeded('uncertain transport, halt pilot')
    return reserve(self,rid)
PilotBatch.reserve=guard
def launch():
    import re
    from stratus.main import run
    from integration import install
    install()
    from stratus.tools.aiopslab.read_traces import ReadTracesTool
    original=ReadTracesTool._run
    def local_trace(self,file_path):
        path=Path(file_path).resolve()
        if (path.parent!=Path.cwd()/'trace_output' or not re.fullmatch(r'traces_[0-9]+[.]csv',path.name)
                or not path.is_file()):
            return 'Only a trace exported in this episode is available.'
        return original(self,str(path))
    ReadTracesTool._run=local_trace
    from guard49 import protect
    from stratus.agent.aiopslab import StratusAgent_AIOpsLab
    with protect(PilotBatch, StratusAgent_AIOpsLab):
        run()
if __name__=='__main__':
    launch()
