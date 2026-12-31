from follow import build,here,Path,subprocess,tempfile,sys,ThreadPoolExecutor
if __name__=='__main__':
    with tempfile.TemporaryDirectory(dir=here.parent,prefix='.lh18-') as temp:
        out=Path(temp)
        build(out)
        subprocess.run(['patch','-p1','-i',str(here/'access.patch')],cwd=out,check=True)
        def launch(j):
            c,a,i=j
            subprocess.run([sys.executable,'-I','-B',str(out/'experiment.py'),c,a,str(i),str(here/'rights')],check=True)
        jobs=[(c,a,i) for i in range(5) for c in ('L2','C','cache') for a in ('control','proposed')]
        with ThreadPoolExecutor(3) as pool:list(pool.map(launch,jobs))
