import sys,json,re,random,os,hashlib;sys.path[:0]=['../actions','../verify'];import run_strong as R,loop as L
from run import norm
R.SYS="You are a careful reader.";R.NP=1500
D=json.load(open('../parser_pilot/data/musique16k_diag.json'));random.Random(71).shuffle(D)
def same(a,b):
    a,b=norm(a).split(),norm(b).split()
    return bool(a and b) and (a==b or set(a)<=set(b) or set(b)<=set(a))
def main(BK,n):
    f0={'claude':R.claude,'codex':R.codex}.get(BK) or R.local(BK);out=f"ur1_{BK.replace(':','_')}.jsonl";C={(z:=json.loads(l))['key']:z for l in open(out)} if os.path.exists(out) else {};g=open(out,'a')
    def f(p):
        k=hashlib.md5(p.encode()).hexdigest()
        if k not in C:y=f0(p)|dict(key=k,prompt=p);C[k]=y;g.write(json.dumps(y,ensure_ascii=False)+'\n');g.flush()
        return C[k]
    Z=[]
    for r in D[:n]:
        ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];ch={}
        N=len(ix.P);ln=[len(p) for p in ix.P];tot=sum(ln);acc=0
        for j in range(N):ch.setdefault(min(3,int(4*acc/tot)),[]).append(j);acc+=ln[j]
        H=r['hops'];q_=lambda q:(lambda t:f'{t[1]} of {t[0]}' if len(t)==2 else q)([x.strip() for x in q.split('>>')])
        st='\n'.join(f"{i}. {re.sub(r'#(\d+)','[any]',q_(h['q']))}" for i,h in enumerate(H,1));T=[];use=0
        for c,J in ch.items():
            y=f("Text:\n"+'\n\n'.join(ix.P[j] for j in J)+f"\n\nRelations to look for, where [any] stands for any entity:\n{st}\n\nList every fact in the text that states one of these relations, for whatever entity it is about. One per line: relation number | entity the fact is about | value. Write NONE if there is none.");use+=y['tout'] or 0
            for l in y['text'].splitlines():
                z=[a.strip() for a in l.strip('-* ').split('|')]
                if len(z)==3 and (m:=re.search(r'\d+',z[0])):T.append((int(m[0]),z[1],z[2],c))
        hs=[]
        for i,h in enumerate(H,1):
            j=num.index(int(h['doc']));c=next(c for c,J in ch.items() if j in J);ref=[H[int(x)-1]['a'] for x in re.findall(r'#(\d+)',h['q'])];sub=re.sub(r'#(\d+)',lambda m:H[int(m[1])-1]['a'],q_(h['q']))
            Ti=[t for t in T if t[0]==i];v=[t for t in Ti if same(t[2],h['a'])];s=[t for t in v if (any(same(t[1],x) for x in ref) if ref else True)]
            b=f("Text:\n"+'\n\n'.join(ix.P[t] for t in ch[c])+f"\n\nQuestion: {sub}\n\nAnswer from the text only, with the shortest possible answer. Write NONE if the text does not state it.\nAnswer:")
            hs.append(dict(q=h['q'],a=h['a'],u=int(bool(s)),uv=int(bool(v)),b=int(same(b['text'].strip().split('\n')[0],h['a'])),n=len(set((norm(t[1]),norm(t[2])) for t in Ti)),btext=b['text'][:80],bound=bool(ref),near=[t[1:3] for t in v][:3]))
        Z.append(dict(id=r['id'],hops=hs,use=use));P=[h for z in Z for h in z['hops']];c22=[[sum(h['u']==u and h['b']==b for h in P) for b in(1,0)] for u in(1,0)];al=lambda f:sum(all(f(h) for h in z['hops']) for z in Z)
        if len(Z)%4==0 or len(Z)==n:print(BK,'câu',len(Z),'chặng',len(P),'| r_u',sum(h['u'] for h in P),'(đúng giá trị',sum(h['uv'] for h in P),') r_b',sum(h['b'] for h in P),'| U1B1,U1B0,U0B1,U0B0',c22[0]+c22[1],'| nối đủ: U',al(lambda h:h['u']),'B',al(lambda h:h['b']),'U rồi vá',al(lambda h:h['u'] or h['b']),'| n_j TB/max',round(sum(h['n'] for h in P)/len(P),1),max(h['n'] for h in P),'| token ra U/câu',sum(z['use'] for z in Z)//len(Z),flush=True)
        json.dump(Z,open(f"ur1_{BK.replace(':','_')}.json",'w'),ensure_ascii=False,indent=1)
if __name__=='__main__':main(sys.argv[1],int(sys.argv[2]))
