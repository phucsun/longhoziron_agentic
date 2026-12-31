"""Tính lại độc lập độ phủ đoạn vàng, KHÔNG dùng paras()/p7_supp. Ba cách gán câu trích cho đoạn, từ chặt tới rộng nhất, để xem kết luận có phụ thuộc cách gán không."""
import json,re,sys,math
sys.argv=['t'];from test_correctness import *
def frag(ev): return [f for x in re.split(r'\.\.\.|…|\\n|\n',re.sub(r'Paragraph \d+:','',ev)) if (f:=' '.join(ref_tok(x)))]
def cover(ev,p,mode):
    P=' '.join(ref_tok(p));W=set(P.split())
    if mode=='nguyên văn, bỏ dấu cách và dấu câu':
        z=lambda x:re.sub(r'\W','',x.lower());return any(len(z(f))>=8 and z(f) in z(p) for f in re.split(r'\.\.\.|…|\\n|\n',re.sub(r'Paragraph \d+:','',ev)))
    for f in frag(ev):
        w=f.split()
        if mode=='nguyên văn ≥5 từ' and len(w)>=5 and f' {f} ' in f' {P} ': return True
        if mode=='rộng: ≥80% từ, mọi độ dài' and sum(x in W for x in w)/len(w)>=.8: return True
    return False
modes=['nguyên văn ≥5 từ','nguyên văn, bỏ dấu cách và dấu câu','rộng: ≥80% từ, mọi độ dài'];rd={m:{} for m in modes};bm={}
G=[(e['id'],g.strip()) for e in E for g in e['gp']];tot=sil=non=ce=0
for e in E:
    docs=pas(CT[e['id']]['context']);ix=P8.IX(CT[e['id']]['context']);z=st();b=set()
    for r in e['A']['rounds']:
        for v in P8.obsR5(ix,r['q'],z).values(): b.add(re.sub(r'^Paragraph \d+: ','',v['evidence']).strip())
    for g in e['gp']: bm[e['id'],g.strip()]=g.strip() in b
    K=ix.K
    for r in e['A']['rounds']:
        for i,t in enumerate(r['raw']):
            tot+=1;full=bool(re.fullmatch(r'\W*unknown\W*',t.strip(),re.I));sil+=full;non+=bool(re.search('[uU]nknown',t))
            d=None if re.match(r'\W*unknown',t,re.I) else R.parse_sub(t)
            if not d: continue
            for g in e['gp']:
                if g.strip() in K[i]:
                    for m in modes: rd[m][e['id'],g.strip()]=rd[m].get((e['id'],g.strip()),False) or cover(str(d.get('evidence') or ''),g,m)
n=len(G);print(len(E),'câu,',n,'đoạn vàng | im lặng thuần',f'{100*sil/tot:.0f}% | tính cả phản hồi PARSER gốc bỏ vì chữ unknown {100*non/tot:.0f}% của {tot}')
ids=[e['id'] for e in E];B={i:[bm[k] for k in G if k[0]==i] for i in ids}
print(f'top-5 BM25: {100*sum(bm.values())/n:.1f}% đoạn vàng, đủ câu {sum(all(v) for v in B.values())}')
for m in modes:
    x=[rd[m].get(k,False) for k in G];only=sum(a and not bm[k] for a,k in zip(x,G));bo=sum(bm[k] and not a for a,k in zip(x,G));D={i:[rd[m].get(k,False) for k in G if k[0]==i] for i in ids}
    d=[100*(sum(B[i])-sum(D[i]))/len(B[i]) for i in ids];rr=random.Random(0);b=sorted(sum(rr.choices(d,k=len(d)))/len(d) for _ in range(2000))
    print(f'reader [{m}]: {100*sum(x)/n:.1f}%, đủ câu {sum(all(v) for v in D.values())} | chỉ reader có {only}, chỉ BM25 có {bo} | BM25−reader TB theo câu {sum(d)/len(d):+.1f} [{b[50]:+.1f};{b[-50]:+.1f}]')
