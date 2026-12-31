"""CPU, thăm dò: câu trích trong E2 (temperature 0, penalty 1,5) khớp nguyên văn tới đâu; có token điều khiển lọt ra không."""
import json,os,re,sys
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../cfgx'];os.environ['FAKE']='1'
import cfgx as X;Z=X.Z
n=e=l=leak=tot=0;bad=[]
for i,r in Z.E.items():
    K=Z.KS(i)
    for q in r['A']['rounds']:
        for k,t in zip(K,q['raw']):
            tot+=1;leak+='<|' in t
            if X.silent(t): continue
            c=X.ws(k);zc=Z.z(k)
            for f in X.frag(t):
                n+=1;a=f in c;b=Z.z(f) in zc;e+=a;l+=b
                if not b and len(bad)<6: bad.append(f[:110])
print('phản hồi',tot,'| lọt token điều khiển',leak,'| mảnh trích',n,'| khớp từng ký tự',round(100*e/n,1),'% | khớp khi bỏ dấu câu/hoa thường',round(100*l/n,1),'%');print(*bad,sep='\n')
