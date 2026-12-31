"""Bộ A: 40 lượt nhận đáp án THẬT trên E2 (đã dùng để phát triển: Claude đọc 16 ca, Codex gán nhãn cả 40). Chỉ là chẩn đoán thăm dò.
Nhãn: cand_ok = đáp án khớp nhãn dữ liệu (strict); suf = mọi đoạn vàng của bộ dữ liệu đã có mảnh trong sổ (thay thế gần đúng, không do model gán)."""
import sys,json,re;sys.path[:0]=['../close','../verify'];from common_log import *
import links as V
T=traj('e2.jsonl');o=[]
for n,i in enumerate(json.load(open('../verify/blind40_key.json'))):
    t=T[i];S=set().union(*[r['led'] for r in t['R']]);o.append(dict(id=f'A{n:02d}',src=i,q=t['q'],frag=[f"{re.sub(chr(10),' ',e)[:700]} (reader's note: {str(d.get('answer'))[:200]})" for _,d,e in V.frags(t['R'])],cand=re.sub(r'\s+',' ',t['pred'])[:300],suf=int(GO[i]<=S),cand_ok=int(bool(t['ok'])),gold=t['gold']))
json.dump(o,open('setA.json','w'),ensure_ascii=False,indent=1);print(len(o),'đủ',sum(x['suf'] for x in o),'đúng',sum(x['cand_ok'] for x in o))
