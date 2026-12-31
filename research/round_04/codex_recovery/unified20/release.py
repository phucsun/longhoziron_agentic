from run import *
with tempfile.TemporaryDirectory(dir=here.parent) as t:
    build(Path(t))
    sys.path.insert(0,t)
    import runtime
    for f in sorted(Path('import_failure').glob('*.json')):
        r=json.loads(f.read_text())
        if 'error' not in r:continue
        assert 'AttributeError: module \'recovery\'' in r['error']
        ns=r['namespace']
        assert ns.startswith('lh18-') and r['initial']
        k=runtime.K+['-n',ns]
        for name,m in r['initial'].items():
            d=json.loads(subprocess.check_output(k+['get','deployment',name,'-o','json']))
            assert d['metadata']['uid']==m['deployment']
            if d['spec']['replicas']==1:
                subprocess.run(k+['scale','deployment',name,'--current-replicas=1','--replicas=0'],check=True)
        print(ns)
