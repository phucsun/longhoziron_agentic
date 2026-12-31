"""Thử bước liệt kê mắt xích bằng model thật trên 40 ca ẩn nhãn của E2 (không thuộc DEV-2). Chỉ đọc mảnh; nhãn đúng/sai chỉ để đối chiếu sau."""
import sys,json;sys.path.insert(0,'../close')
from common_log import *
from replay import oneshot_p
import links as V
K=json.load(open('blind40_key.json'));T=traj('e2.jsonl');llm=L.cached('cache_smoke.jsonl');o=[]
for n,i in enumerate(K,1):
    t=T[i];F=V.frags(t['R']);y=llm(oneshot_p(t['q'],V.prompt(t['q'],F,t['pred'][:300]),V.VER),600);Z=V.parse(y[0]);S=V.states(Z,F,IX[i]) if Z else None
    o.append(dict(n=n,id=i,ok=bool(t['ok']),q=t['q'],pred=t['pred'][:80],S=S,raw=None if Z else y[0][:300],tok=y[2]));print(n,'đúng' if t['ok'] else 'SAI ',t['q'][:70],'|',t['pred'][:40],'\n    ',[(s['need'][:70],s['value'][:30],s['state']) for s in S] if S else y[0][:200],flush=True)
json.dump(o,open('smoke40.json','w'),ensure_ascii=False,indent=1);w=lambda x:x['S'] and any(s['state']!='VERIFIED' for s in x['S'])
for k in(True,False):Z=[x for x in o if x['ok']==k];print('đúng' if k else 'sai',len(Z),'có mắt xích chưa vững',sum(bool(w(x)) for x in Z),'không đọc được',sum(x['S'] is None for x in Z))
