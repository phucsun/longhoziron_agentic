"""Dấu hiệu trong lượt nhận đáp án + phần đoạn đã trích bị reader cắt. Không gọi model."""
import sys,re,json,random;sys.path.insert(0,'../close')
from common_log import *
from run import norm
raw={(e:=json.loads(l))['id']:e for l in open('../parser_pilot/e2.jsonl')};T=traj('e2.jsonl')
P={'suy diễn (suggest/appear/seem/likely/would be)':r'\b(suggests?|appears?|seems?|likely|probably|implies|would be|presumably)\b','kiến thức ngoài (I know/actually/known)':r'\b(I know|from my knowledge|my knowledge|is actually|commonly known|I recall)\b','nói cần kiểm nhưng vẫn nhận (let me verify…)':r'\b(let me verify|let me double|should verify|need to verify|checking if)\b','nêu mâu thuẫn':r'\b(conflict|contradict|inconsisten|discrepan)','thừa nhận thiếu':r"(not explicitly|doesn't (explicitly )?(state|mention)|does not (explicitly )?(state|mention)|no direct|not specified|not directly)",'dựa vào trường answer':r'\b(answer (field|given|indicates|says|is given)|the answer (indicates|field))'}
la={i:(t:=raw[i]['A']['trace'])[t.rfind('</tool_call>')+12:] for i in T if T[i]['st']=='answered'}
ok=[i for i in la if T[i]['ok']];bad=[i for i in la if not T[i]['ok']];print('đúng',len(ok),'sai',len(bad))
for k,p in P.items():
    a=sum(bool(re.search(p,la[i],re.I)) for i in ok);b=[i for i in bad if re.search(p,la[i],re.I)];print(f'{k}: đúng {a} ({100*a/len(ok):.0f}%) sai {len(b)} ({100*len(b)/len(bad):.0f}%) | nếu kích hoạt: precision {100*len(b)/max(1,a+len(b)):.0f}%')
for i in ['2wiki-8486','hqa-103','hqa-125','hqa-160','hqa-190']:
    t=T[i];g=[norm(x) for x in t['gold']]
    for j in set().union(*[r['led'] for r in t['R']]):
        if any(f' {x} ' in f' {IX[i].n[j]} ' for x in g):print('\n',i,t['q'],t['gold'],'|',t['pred'][:80],'\n  ĐOẠN',IX[i].P[j][:900])
A=[l.split('|')[1] for l in []]
ids=re.findall(r'^## \d+\. (\S+)',open('accept.md').read(),re.M);random.seed(54);good=random.sample([i for i in ok if len(set().union(*[r['led'] for r in T[i]['R']]))>=1],24);mix=ids+good;random.shuffle(mix);o=[]
for n,i in enumerate(mix,1):
    fr=list(dict.fromkeys(json.dumps({'evidence':re.sub(r'\s+',' ',str(d.get('evidence') or d.get('raw_response') or ''))[:600],'answer':str(d.get('answer') or '')[:200]},ensure_ascii=False) for r in T[i]['R'] for d in r['found'].values()))
    o.append(f"## Ca {n}\nHỏi: {T[i]['q']}\nMảnh lead thấy:\n"+'\n'.join(f' [{k}] {x}' for k,x in enumerate(fr,1))+f"\nLượt nhận đáp án: {re.sub(r'\s+',' ',la[i])[:1300]}\nĐáp án: {re.sub(r'\s+',' ',T[i]['pred'])[:250]}\n")
open('blind40.md','w').write('\n'.join(o));json.dump(mix,open('blind40_key.json','w'));print(len('\n'.join(o)))
