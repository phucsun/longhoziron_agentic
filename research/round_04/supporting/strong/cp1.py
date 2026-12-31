import sys,json,re,hashlib,os;sys.path[:0]=['../actions','../verify'];import run_strong as R,loop as L,ur1 as U,cutan as K
from run import norm
def main(BK):
    f0={'claude':R.claude,'codex':R.codex}.get(BK) or R.local(BK);out=f"cp1_{BK.replace(':','_')}.jsonl";C={(z:=json.loads(l))['key']:z for l in open(out)} if os.path.exists(out) else {};g=open(out,'a');D={r['id']:r for r in U.D};Z=[]
    def f(p):
        k=hashlib.md5(p.encode()).hexdigest()
        if k not in C:y=f0(p)|dict(key=k,prompt=p);C[k]=y;g.write(json.dumps(y,ensure_ascii=False)+'\n');g.flush()
        return C[k]['text']
    for i,H,T,hp in K.tables(BK):
        ref=[[int(x) for x in re.findall(r'#(\d+)',h['q'])] for h in H]
        if any(r!=[j] for j,r in enumerate(ref[1:],1)) or ref[0]:continue
        ix=L.IX(D[i]['context']);N=len(ix.P);ln=[len(p) for p in ix.P];tot=sum(ln);acc=0;ch={}
        for j in range(N):ch.setdefault(min(3,int(4*acc/tot)),[]).append(j);acc+=ln[j]
        num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl]
        for j in range(len(H)-1):
            if hp[j]['u'] or hp[j]['b']:continue
            end=[(t[1],t) for t in T if t[0]==j+2]
            for m in range(j+3,len(H)+1):end=[(s,u) for s,t in end for u in T if u[0]==m and U.same(u[1],t[2])]
            X=list({norm(s):s for s,_ in end}.values());gold=H[j]['a'];d=num.index(int(H[j]['doc']));J=next(J for J in ch.values() if d in J);t=[x.strip() for x in H[j]['q'].split('>>')];s=f'{t[1]} of {t[0]}' if len(t)==2 else H[j]['q'];s=re.sub(r'#(\d+)',lambda m:H[int(m[1])-1]['a'],s);tx="Text:\n"+'\n\n'.join(ix.P[p] for p in J)+f"\n\nQuestion: {s}\n\n"
            loose=f(tx+"The text may not state this directly. Infer the most likely answer from the text. Always give the single best answer, as short as possible, then on a new line your confidence from 0 to 1.\nAnswer:")
            def two(X):return f(tx+"The answer, if the text supports one, is among these candidates:\n"+'\n'.join(f'- {x[:120]}' for x in X)+"\n\nChoose the candidate that the text connects to the question, even if the connection is not stated directly. If the text gives no reason to prefer any candidate, write NONE. Reply with the candidate only.\nAnswer:") if X else 'NONE'
            has=any(U.same(x,gold) for x in X);neg=[x for x in X if not U.same(x,gold)];a,b=two(X),two(neg);h1=lambda a:a.strip().split('\n')[0]
            z=dict(id=i,j=j+1,q=s,gold=gold,x=len(X),has=has,loose=int(U.same(h1(loose),gold)),two=int(U.same(h1(a),gold)),neg_none=int(norm(h1(b))=='none') if neg else None,text_has=int(f' {norm(gold)} ' in f' {norm(ix.P[d])} '));Z.append(z);print(z,'| LOOSE',h1(loose)[:50],'| TWO',h1(a)[:50],'| TWO−',h1(b)[:50],flush=True)
    n=len(Z);v=[z for z in Z if z['has']];w=[z for z in Z if z['neg_none'] is not None];print(BK,'ca',n,'có vàng trong tập',len(v),'| LOOSE',sum(z['loose'] for z in Z),'(trên ca có vàng',sum(z['loose'] for z in v),') TWO',sum(z['two'] for z in v),'| TWO− trả NONE',sum(z['neg_none'] for z in w),'/',len(w))
    json.dump(Z,open(f"cp1_{BK.replace(':','_')}.json",'w'),ensure_ascii=False,indent=1)
if __name__=='__main__':main(sys.argv[1])
