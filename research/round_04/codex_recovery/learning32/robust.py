from evaluate import *
from shape import bank,features,fitshape,mask
from time import process_time
def bounds(V,P,w):
    M=mask(V,w)
    A=V[M]
    q=P[:,M]
    q=q/q.sum(1,keepdims=True)
    sig=np.delete(A,2,1)
    unique=np.array([len(set(A[(sig==s).all(1),2]))==1 for s in sig])
    one=np.eye(5)[A[:,2]]
    point=q@one
    lo=q@(one*unique[:,None])
    assert np.all(lo<=point+1e-10)
    return dict(robust=lo.min(0),hull=point.min(0),alias=lo[1],unit=point[1])
def main():
    Path('r5').mkdir()
    for g,t,ids,W in folds():
        start=process_time()
        V,c=bank(t)
        F=features(V)
        P=np.array([norm(np.ones(len(V))),norm(np.exp(F.sum(1))),fitshape(V,F,t)])
        rows=[{k:v.tolist() for k,v in bounds(V,P,w).items()} for w in W]
        Path(f'r5/{g}-all.json').open('x').write(json.dumps([ids,rows,process_time()-start]))
if __name__=='__main__':main()
