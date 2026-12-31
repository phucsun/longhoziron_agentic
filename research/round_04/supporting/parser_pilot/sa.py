import json
from math import comb
A={(e:=json.loads(l))['id']:e for l in open('e2.jsonl')};S={(e:=json.loads(l))['id']:e for l in open('e2s.jsonl')}
I=[i for i in A if i in S];w=sum(S[i]['A']['sub_em']>A[i]['A']['sub_em'] for i in I);l=sum(S[i]['A']['sub_em']<A[i]['A']['sub_em'] for i in I);n=w+l
print('S-A n',len(I),'thắng',w,'thua',l,'p',min(1,2*sum(comb(n,k) for k in range(min(w,l)+1))/2**n) if n else 1,'câu đổi quỹ đạo',sum(S[i]['A']['trace']!=A[i]['A']['trace'] for i in I))
