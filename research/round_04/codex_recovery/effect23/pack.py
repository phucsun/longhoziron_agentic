"""Archive only allowlisted checkpoint outputs. No credentials or kubeconfig."""
from pathlib import Path
import hashlib,json,tarfile,re
root=Path(__file__).resolve().parent
work=root.parents[3]/'.venv-pc17/official21/effect23'
out=root/'traces23.tar.gz'
entries=[]
for group,count in [('runs',60),('structure',40)]:
    checkpoints=sorted((work/group).glob('*/checkpoint.json'))
    assert len(checkpoints)==count
    for f in checkpoints:
        entries.append(f)
        for k,h in json.loads(f.read_text()).items():
            assert re.fullmatch(r'(agent\.log|decisions\.jsonl|(before|live|step[0-9]+|sensor|outside|result|commits|final)\.json)',k)
            path=f.parent/k
            assert hashlib.sha256(path.read_bytes()).hexdigest()==h
            entries.append(path)
with tarfile.open(out,'x:gz') as tar:
    for f in entries:tar.add(f,arcname=str(f.relative_to(work)))
with tarfile.open(out) as tar:
    for m in tar.getmembers():
        assert hashlib.sha256(tar.extractfile(m).read()).digest()==hashlib.sha256((work/m.name).read_bytes()).digest()
print(len(entries),'files verified')
