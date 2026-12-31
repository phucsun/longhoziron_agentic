"""Regenerate decisions in a scratch directory. Ignore only timing columns."""
import csv, subprocess, sys, tempfile
from pathlib import Path

def read(p):
    with p.open() as f:
        return [{k:v for k,v in row.items() if not k.endswith('_us')} for row in csv.DictReader(f)]

def run():
    with tempfile.TemporaryDirectory() as d:
        for name,script in [('predictions.csv','run.py'),('sequential.csv','stream.py')]:
            p=Path(d)/name
            subprocess.run([sys.executable,'-B',script,str(p)],check=True)
            got,expected=read(p),read(Path(name))
            assert got==expected
            print(name,len(got),'decisions and queries reproduced')
if __name__=='__main__':run()
