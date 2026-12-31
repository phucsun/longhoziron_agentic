import sys,json,re,os,hashlib,threading;sys.path[:0]=['../actions','../verify'];import run_strong as R,loop as L,ur1 as U,joinlib as J
from concurrent.futures import ThreadPoolExecutor
from run import norm
BK,n=sys.argv[1],int(sys.argv[2]);f0={'claude':R.claude,'codex':R.codex}.get(BK) or R.local(BK);out=f"jr1_{BK.replace(':','_')}.jsonl";C={};LK=threading.Lock()
for p in(f"ur1_{BK.replace(':','_')}.jsonl",out):
    if os.path.exists(p):C|={(z:=json.loads(l))['key']:z for l in open(p)}
g=open(out,'a')
def f(p,m):   # m: bộ đếm của nhánh
    k=hashlib.md5(p.encode()).hexdigest()
    if k not in C:
        y=f0(p)|dict(key=k,prompt=p)
        with LK:C[k]=y;g.write(json.dumps(y,ensure_ascii=False)+'\n');g.flush()
    y=C[k];m['tin']+=y['tin'] or 0;m['tout']+=y['tout'] or 0;m['calls']+=1;return y['text'].strip()
def ok(p,G):return any(norm(p)==norm(a) or (U.same(p,a) and len(norm(p).split())<=len(norm(a).split())+3) for a in G)
nat=lambda q:(lambda t:f'{t[1]} of {t[0]}' if len(t)==2 else q)([x.strip() for x in q.split('>>')])
refs=lambda q:[int(x) for x in re.findall(r'#(\d+)',q)]
def P1(ix,s,m,hint=()):
    v=ix(s);top=sorted(sorted(range(ix.N),key=lambda j:-v[j])[:5]);h=('\n\nEntities that other parts of the document connect to the next step (the answer may be one of them, or none of them):\n'+'\n'.join('- '+x[:100] for x in hint)) if hint else ''
    return f("Text:\n"+'\n\n'.join(ix.P[j] for j in top)+h+f"\n\nQuestion: {s}\n\nAnswer from the text with the shortest possible answer. If the text does not state it directly, give the answer it best supports. Write NONE only if the text gives no basis for any answer.\nAnswer:",m).split('\n')[0].strip(' .*')
def one(r):
    ix=L.IX(r['context']);H=r['hops'];k=len(H);G=r['answers'];o={};M=lambda d=0:dict(tin=0,tout=0,calls=0,depth=d)
    q0=r['input'];m=M(1);a='BỎ (num_ctx 8192 không chứa nổi 16K)' if BK not in('claude','codex') else f("Text:\n"+'\n\n'.join(ix.P)+f"\n\nQuestion: {q0}\n\nAnswer from the text with the shortest possible answer.\nAnswer:",m).split('\n')[0];o['FULL']=m|dict(a=a)
    m=M(k);V={}
    for i,h in enumerate(H,1):V[i]=P1(ix,re.sub(r'#(\d+)',lambda x:V[int(x[1])],nat(h['q'])),m)
    o['SEQ']=m|dict(a=V[k],V=list(V.values()))
    N=len(ix.P);ln=[len(p) for p in ix.P];tot=sum(ln);acc=0;ch={}
    for j in range(N):ch.setdefault(min(3,int(4*acc/tot)),[]).append(j);acc+=ln[j]
    st='\n'.join(f"{i}. {re.sub(r'#(\d+)','[any]',nat(h['q']))}" for i,h in enumerate(H,1));T=[];b=M(1)
    for c,I in ch.items():
        t=f("Text:\n"+'\n\n'.join(ix.P[j] for j in I)+f"\n\nRelations to look for, where [any] stands for any entity:\n{st}\n\nList every fact in the text that states one of these relations, for whatever entity it is about. One per line: relation number | entity the fact is about | value. Write NONE if there is none.",b);T+=[(*x,c) for x in J.parse(t,k)]
    o['T']=T
    def rows(i,V):   # bộ của chặng i khớp giá trị đã có; ưu tiên khớp đúng hẳn
        rf=refs(H[i-1]['q']);R_=[t for t in T if t[0]==i]
        if not rf:return R_
        e=[t for t in R_ if any(J.key(t[1])==J.key(V[x]) for x in rf)];return e or [t for t in R_ if any(U.same(t[1],V[x]) for x in rf)]
    def walk(mode):
        m=dict(b);V={};cuts=[]
        # duyệt sâu trên bảng: đi xa nhất có thể rồi mới đọc lại ở chỗ đứt
        def far(i,V):
            best=(i,V)
            if i>k:return best
            for t in rows(i,V):
                z=far(i+1,V|{i:t[2]})
                if z[0]>best[0]:best=z
                if best[0]>k:break
            return best
        i,V=far(1,{})
        while i<=k:
            if mode=='OPEN':return m|dict(a='NONE',cuts=[i])
            hint=[]
            if mode=='TWO' and i<k and all(refs(H[x]['q'])==[x] for x in range(i,k)):
                E=[(t[1],t[2]) for t in T if t[0]==i+1]
                for x in range(i+2,k+1):E=[(s,t[2]) for s,v in E for t in T if t[0]==x and U.same(t[1],v)]
                hint=list({J.key(s):s for s,_ in E}.values())[:15]
            s=re.sub(r'#(\d+)',lambda x:V[int(x[1])],nat(H[i-1]['q']));v=P1(ix,s,m,hint);m['depth']+=1;cuts.append(dict(i=i,s=s,v=v,hint=len(hint),has=any(U.same(x,H[i-1]['a']) for x in hint),gold=H[i-1]['a']));i,V=far(i+1,V|{i:v})
        return m|dict(a=V[k],cuts=cuts,V=list(V.values()))
    for x in('OPEN','FWD','TWO'):o[x]=walk(x)
    m=dict(b);m['depth']=2;o['OPENL']=m|dict(a=f(f"Facts found in a document, as (entity | value) under each step:\n"+'\n'.join(f"Step {i}: {re.sub(r'#(\d+)',r'[answer of step \1]',nat(h['q']))}\n"+('\n'.join(f'- {t[1]} | {t[2]}' for t in T if t[0]==i) or '(nothing found)') for i,h in enumerate(H,1))+f"\n\nQuestion: {q0}\n\nAnswer with the shortest possible answer. If the facts do not state it directly, give the answer they best support.\nAnswer:",m).split('\n')[0]);m.pop('a',None);o['OPENL']|={k_:m[k_] for k_ in('tin','tout','calls')}
    for x in o:
        if x!='T':o[x]['ok']=int(ok(o[x]['a'],G))
    return dict(id=r['id'],G=G,gold=[h['a'] for h in H],**o)
if __name__=='__main__':
    with ThreadPoolExecutor(4 if BK in('claude','codex') else 1) as ex:Z=list(ex.map(one,U.D[:n]))
    json.dump(Z,open(f"jr1_{BK.replace(':','_')}.json",'w'),ensure_ascii=False,indent=1);A=['FULL','SEQ','OPEN','OPENL','FWD','TWO']
    for z in Z:print(z['id'][:24],z['G'][0][:30],'|',' '.join(f"{a}{z[a]['ok']}[{z[a]['a'][:22]}]" for a in A))
    for a in A:print(BK,n,a,'đúng',sum(z[a]['ok'] for z in Z),'độ sâu TB',round(sum(z[a]['depth'] for z in Z)/n,2),'token vào/ra mỗi câu',sum(z[a]['tin'] for z in Z)//n,sum(z[a]['tout'] for z in Z)//n,'lượt',round(sum(z[a]['calls'] for z in Z)/n,1))
    K=[c for z in Z for c in z['TWO']['cuts']];print('chỗ đứt',len(K),'có gợi ý phải',sum(c['hint']>0 for c in K),'gợi ý chứa vàng',sum(c['has'] for c in K));print('đọc lại trúng: FWD',sum(U.same(c['v'],c['gold']) for z in Z for c in z['FWD']['cuts']),'/',sum(len(z['FWD']['cuts']) for z in Z),'TWO',sum(U.same(c['v'],c['gold']) for c in K),'/',len(K))
