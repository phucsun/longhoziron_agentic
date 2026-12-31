"""Đóng băng 16 ca: kế hoạch, giá trị vàng, đoạn nguồn vàng, bảng thô worker xuất, đầu ra các nhánh. Không gọi model."""
import json,sys,re,os;sys.path[:0]=['.','../actions','../verify'];sys.argv=['x','claude','0'];import jr1 as X
Z=json.load(open('jr1_claude.json'));B=json.load(open('jr1b_claude.json'));D={r['id']:r for r in X.U.D};o=[]
for z,b in zip(Z,B):
    r=D[z['id']];o.append(dict(n=len(o)+1,id=z['id'],question=r['input'],answers=z['G'],plan=[X.nat(h['q']) for h in r['hops']],gold=z['gold'],gold_passage=[h['text'] for h in r['hops']],table=[list(t) for t in z['T']],out={a:b[a]['a'] for a in('FULL','SEQ','OPEN','OPENL','FWD')},fwd_cuts=b['FWD']['cuts']))
json.dump(o,open('gap/cases.json','w'),ensure_ascii=False,indent=1)
for c in o:
    print(f"\n#{c['n']} {c['id'][:22]} Q: {c['question']}\n  vàng {c['gold']}")
    for i,p in enumerate(c['plan'],1):
        R=[t for t in c['table'] if t[0]==i];print(f"  [{i}] {p} — {len(R)} bộ");key=set(re.findall(r'\w{4,}',(c['gold'][i-1]+' '+(c['gold'][i-2] if i>1 else p)).lower()))
        S=[t for t in R if key&set(re.findall(r'\w{4,}',(t[1]+' '+t[2]).lower()))] or R[:3]
        for t in (R if len(R)<=8 else S[:8]):print('      ',t[1][:75],'|',t[2][:95],'| c',t[3])
        print('       nguồn:',c['gold_passage'][i-1][:330].replace('\n',' '))
    print('  ra',{a:v[:60] for a,v in c['out'].items()})
