"""One entry point for the composed method on fresh paired scripted fixtures."""
import argparse
from follow import build,here,Path,sys,tempfile,subprocess,ThreadPoolExecutor

def compose(folder):
    build(folder)
    # Use the operational authorization checks with the current kind identity.
    # The restricted service account fixture is isolated in access_run.py.
    diff=(here/'access.patch').read_text().split('--- a/experiment.py')[0]
    subprocess.run(['patch','-p1'],input=diff,text=True,cwd=folder,check=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('output',type=Path,help='new directory for paired observations')
    args=p.parse_args()
    dest=args.output.resolve()
    dest.mkdir(mode=0o700)
    with tempfile.TemporaryDirectory(dir=here.parent,prefix='.lh18-') as tmp:
        folder=Path(tmp)
        compose(folder)
        def pair(case):
            for a in ('control','proposed'):
                subprocess.run([sys.executable,'-I','-B',str(folder/'experiment.py'),case,a,'18',str(dest)],check=True)
        with ThreadPoolExecutor(2) as pool:
            list(pool.map(pair,['multi','L1','L2','C','hot','quiet']))
