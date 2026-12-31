"""Copy only public Kubernetes binaries from cached kind image layers."""
import subprocess as sp,json,tarfile,shutil,os,pathlib
base=['docker','exec','stratus48-r48-aba-original-control-plane','ctr','-n','k8s.io']
def read(d):return json.loads(sp.check_output(base+['content','get',d]))
for line in sp.check_output(base+['images','list'],text=True).splitlines():
    ref,_,digest,*_=line.split()
    b=ref.split('/')[-1].split(':')[0]
    if b not in ('kube-apiserver','kube-controller-manager','etcd') or pathlib.Path(b).exists():continue
    m=read(digest)
    if 'manifests' in m:m=read(next(x['digest'] for x in m['manifests'] if x['platform']['architecture']=='amd64' and x['platform']['os']=='linux'))
    for layer in m['layers'][::-1]:
        if layer['size']<4000000:continue
        with sp.Popen(base+['content','get',layer['digest']],stdout=sp.PIPE) as p:
            with tarfile.open(mode='r|*',fileobj=p.stdout) as tf:
                for t in tf:
                    if t.isfile() and t.name.split('/')[-1]==b:
                        with open(b,'xb') as f:shutil.copyfileobj(tf.extractfile(t),f)
                        os.chmod(b,0o700)
                        print(b,ref,digest)
            p.stdout.read()
        if pathlib.Path(b).exists():break
