"""Recompute DEV in memory; byte-compare with archived rows. No file writes."""
import subprocess,sys,time,json
from pathlib import Path
here=Path(__file__).resolve().parent
for cmd,name in [('dev.py','v1'),('mutate.py','v2'),('influence.py sau','v3_sau'),('influence.py ca','v3_ca'),('witness.py sau','v4_sau'),('witness.py ca','v4_ca'),('transfer.py','transfer'),('checks.py','checks'),('raw_check.py','raw_check')]:
    start=time.monotonic()
    out=subprocess.check_output([sys.executable,'-B',*cmd.split()],cwd=here)
    if out!=(here/(name+'.jsonl')).read_bytes():raise ValueError(name)
    print(cmd,'identical',len(out.splitlines()),round(time.monotonic()-start,2),'seconds',flush=True)
