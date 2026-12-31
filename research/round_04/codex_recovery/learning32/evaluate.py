"""Read predictions only after every batch is frozen."""
from public import *
import math
def target(i):
    return json.loads((source/f'raw/{i:03}-twin.json').read_text())['goal']['y']
def load(folder,label):
    data={}
    for g in range(3):
        ids,rows,cost=json.loads(Path(f'{folder}/{g}-{label}.json').read_text())
        assert len(ids)==len(rows)
        data.update(zip(ids,rows))
    assert sorted(data)==list(range(120))
    return [data[i] for i in range(120)]
def summarize(folder,label):
    data=load(folder,label)
    X,groups=prepare()
    truth=np.array([target(i) for i in range(120)])
    initial=np.array([w[-1][1] for w in X])
    print(label,'ok wrong coverage_count harm macro NLL by-law')
    methods=list(data[0])
    for m in methods:
        if m[-1].isdigit():continue
        p=np.array([r[m] for r in data])
        assert np.allclose(p.sum(axis=1),1)
        correct=p.argmax(1)==truth
        harm=(~correct)&(initial==truth)
        by=[sum(correct[i] for i in range(120) if groups[i]==g) for g in range(3)]
        macro=np.mean(np.array(by)/[60,40,20])
        print(m,int(correct.sum()),int(120-correct.sum()),120,int(harm.sum()),round(macro,3),
              round(-np.log(np.maximum(1e-12,p[np.arange(120),truth])).mean(),3),*map(int,by))
        if m in ('Bmap','Enum','mono','affine'):
            cert=(p>0).sum(1)==1
            print(m+'-strict',int(sum(correct&cert)),int(sum(~correct&cert)),int(cert.sum()),int(sum(harm&cert)))
        if m+'0' in methods:
            print('  seeds',[int(sum(np.array([r[m+str(j)] for r in data]).argmax(1)==truth)) for j in range(5)])
if __name__=='__main__':
    for label in ('12','36','all'):summarize(sys.argv[1],label)
