from public import *
Path('r3valid').mkdir()
for f in sorted(Path('r3').glob('*.json')):
    ids,rows,c=json.loads(f.read_text())
    z=Counter()
    for r in rows:
        for k,p in r.items():
            if not np.isfinite(p).all():
                z[k]+=1
                r[k]=r['unique']
    print(f,z)
    Path('r3valid',f.name).open('x').write(json.dumps([ids,rows,c],allow_nan=False))
