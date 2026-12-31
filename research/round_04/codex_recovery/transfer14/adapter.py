"""Only synchronous ConfigMap fixture subjects. No live execution transport."""
from model import arms,bind,belief,decide
def observe(o):
    m=o['metadata']
    if (o['kind'],o['apiVersion'])!=('ConfigMap','v1'):raise ValueError()
    return tuple(m[x] for x in ('namespace','name','uid','resourceVersion')),dict(o['data'])
def propose(obj,history,D,pre,context,Q,read,labels,attested=False):
    if not attested or not history or len(labels)!=3:return None
    rev,data=observe(obj)
    l=tuple(int(data[k]) for k in 'ABC')
    if tuple(z[0][1] for z in D)!=l or str(D[0][0][0][0])!=data['X']:return None
    options=arms(history)['joint']
    G=bind(options,labels)
    B=belief(G,D,pre,context,Q)
    p,q=decide(B,l,read,2,3)
    if p is None:return None
    return rev,{'X':str(pre)}|{'ABC'[j]:str(v) for j,v in p.items()}
def execute(obj,plan,write,allowed):
    if plan is None:return False
    rev,patch=plan
    if observe(obj)[0]!=rev or set(patch)-set(allowed):return False
    result=write(obj,patch,rev[-1],False)
    key,old=observe(obj)
    got,new=observe(result)
    return got[:3]==key[:3] and new==old|patch
def undo(stack,obj,plan,write,allowed):
    node=stack.peek()
    if node is None or not execute(obj,plan,write,allowed):return False
    if stack.peek() is not node:return False
    stack.pop()
    return True
