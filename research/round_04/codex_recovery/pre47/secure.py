"""Key stays in memory. Never send it via shell, argv, or reports."""
import os,re,sys,subprocess
from pathlib import Path
root=Path(__file__).resolve().parents[4]
keys=re.findall(rb'sk-[A-Za-z0-9_-]{32,}',(root/'api-key.md').read_bytes())
if len(keys)!=1: raise SystemExit('invalid key file format')
key=keys.pop()
model='gpt-4.1-mini-2025-04-14'
if sys.argv[1]=='model':
    import httpx
    try:
        with httpx.Client(timeout=25,trust_env=False,follow_redirects=False) as c:
            response=c.get('https://api.openai.com/v1/models/'+model,headers={'Authorization':'Bearer '+key.decode()})
            print('model GET',response.status_code)
            ok=response.status_code==200 and response.json().get('id')==model
    except Exception as e:
        print(type(e).__name__)
        ok=False
    sys.exit(0 if ok else 1)
if sys.argv[1]!='run' or os.getenv('PILOT47_AUTHORIZED')!='YES': raise SystemExit(2)
assert Path(os.environ['STRATUS_BATCH_LEDGER'])==root/'.pilot47/batch.db'
assert os.environ['MODEL_AGENTS']==os.environ['MODEL_TOOLS']==model
assert not any('mock' in arg.lower() for arg in sys.argv[2:])
os.environ.update(API_KEY_AGENTS=key.decode(),API_KEY_TOOLS=key.decode())
with subprocess.Popen([sys.executable,'-B','-u',str(Path(__file__).with_name('production.py')),*sys.argv[2:]],stdout=subprocess.PIPE,stderr=subprocess.STDOUT) as proc:
    for line in proc.stdout:
        sys.stdout.buffer.write(line.replace(key,b'[REDACTED]'))
    sys.exit(proc.wait())
