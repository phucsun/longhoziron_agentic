"""Phân tích SUP-1. python3 an_sup1.py C|A"""
import sys,json,os,re,random;H=os.path.dirname(os.path.abspath(__file__));import run_strong as R
S=sys.argv[1];X=json.load(open(f'{H}/set{S}.json'));nm=lambda s:re.sub(r'\b(a|an|the)\b|[^a-z0-9 ]',' ',str(s).lower()).split()
has=lambda v,t:f" {' '.join(nm(v))} " in f" {' '.join(nm(t))} " and bool(nm(v))
def code(z,P,x):
    st=z.get('steps') or [];V={}
    for i,p in enumerate(P,1):
        s=next((s for s in st if isinstance(s,dict) and s.get('step')==i),None);v=s and s.get('value');k=s and s.get('item')
        if not v or not isinstance(k,int) or not 1<=k<=len(x['frag']) or not has(v,x['frag'][k-1]):return 0
        if any(int(r) not in V for r in re.findall(r'#(\d+)',p)) or not all(has(V[int(r)],x["frag"][k-1]) for r in re.findall(r"#(\d+)",p)):return 0
        V[i]=v
    return 1
def met(p,y):   # p,y: 1=ĐỦ. Lớp dương = THIẾU
    tp=sum(a==0==b for a,b in zip(p,y));fn=sum(b==0!=a for a,b in zip(p,y));fp=sum(a==0!=b for a,b in zip(p,y));tn=sum(a==1==b for a,b in zip(p,y));t=tp/max(1,tp+fn);f=fp/max(1,fp+tn);pr=tp/max(1,tp+fp);return dict(BA=50*(t+1-f),TPR=100*t,FPR=100*f,P=100*pr,F1=100*2*pr*t/max(1e-9,pr+t))
def auc(s,y):
    a=[u for u,v in zip(s,y) if v];b=[u for u,v in zip(s,y) if not v];return 100*sum((u>v)+.5*(u==v) for u in a for v in b)/max(1,len(a)*len(b))
Y=[x['suf'] for x in X];G=[x['id'].split('|')[0] for x in X];out={}
def boot(f,n=2000):
    r=random.Random(0);g=sorted(set(G));ix={k:[i for i,q in enumerate(G) if q==k] for k in g};v=[]
    for _ in range(n):v.append(f([i for k in r.choices(g,k=len(g)) for i in ix[k]]))
    v.sort();return v[int(.025*n)],v[int(.975*n)]
ba=lambda p,I:met([p[i] for i in I],[Y[i] for i in I])['BA']
for B in('claude','codex','qwen3.5_4b','gemma3_4b','gemma3_12b'):
    f=f'{H}/raw_{B}_{S}.jsonl'
    if not os.path.exists(f):continue
    C={z['key']:z for z in map(json.loads,open(f))};print(f"\n== {B}: {len(C)} lượt, model {sorted({str(z['model']) for z in C.values()})}, gọi công cụ {sum(z['tool'] for z in C.values())}, s/lượt {sum(z['sec'] for z in C.values())/len(C):.1f}")
    J={}
    for c in('ans','evi','fill'):
        Z=[C.get(x['id']+'|'+c) for x in X];z=[R.js(q['text']) if q and not q['tool'] else None for q in Z];miss=sum(q is None for q in Z);bad=-miss+sum(not(isinstance(q,dict) and isinstance(q.get('sufficient'),bool)) for q in z)
        if sum(q is None for q in Z)==len(X):continue
        z=[q if isinstance(q,dict) and isinstance(q.get('sufficient'),bool) else None for q in z];J[c]=z
        p=[int(q['sufficient']) if q else 1-y for q,y in zip(z,Y)]
        if miss:print(c,'CHƯA ĐỦ LƯỢT: thiếu',miss,'— không tính chỉ số');J.pop(c);continue
        s=[float(q['p_sufficient']) if q and isinstance(q.get('p_sufficient'),(int,float)) else .5 for q in z]
        pr=sum((s[i]>s[j])+.5*(s[i]==s[j]) for i in range(len(X)) for j in range(len(X)) if G[i]==G[j] and Y[i]>Y[j]);m=met(p,Y);l,h=boot(lambda I:ba(p,I));out[B,c]=p
        w=[x['cand_ok'] for x in X];a=[int(bool(q) and q.get('answer') is not None and any(' '.join(nm(g))==' '.join(nm(q['answer'])) for g in(x['gold'] if isinstance(x['gold'],list) else [x['gold']]))) for q,x in zip(z,X)]
        print(f"{c:5}"+' '.join(f'{k} {v:5.1f}' for k,v in m.items())+f" AUROC {auc(s,Y):5.1f} [{l:.0f};{h:.0f}] cặp đúng {pr:.1f}/{len(X)//2 if S=='C' else 0} hỏng {bad}{' CHƯA CHẠY '+str(miss) if miss else ''} | ĐỦ: đáp án đúng {sum(u for u,y in zip(a,Y) if y)}/{sum(Y)}; sai→đúng {sum(u and not v and y for u,v,y in zip(a,w,Y))}/{sum(1 for v,y in zip(w,Y) if y and not v)} đúng→sai {sum(v and not u and y for u,v,y in zip(a,w,Y))}/{sum(1 for v,y in zip(w,Y) if y and v)}"+(f" | THIẾU theo kiểu "+' '.join(f"{k}:{sum(1-u for u,x in zip(p,X) if not x['suf'] and x['kind']==k)}/{sum(1 for x in X if not x['suf'] and x['kind']==k)}" for k in 'ERM') if S=='C' else ''))
        if c=='ans':
            q=[int(bool(u and u.get('proposed_answer_supported'))) for u in z];yy=[x['suf']*x['cand_ok'] for x in X] if S=='C' else w;m=met(q,yy);print('   đáp án được hỗ trợ:',' '.join(f'{k} {v:.1f}' for k,v in m.items()),'(nhãn: đủ & đáp án đúng)' if S=='C' else '(nhãn: đáp án đúng)')
    if 'fill' in J:
        P={i:R.js(C[i+'|plan']['text'],'[') for i in set(G) if i+'|plan' in C};p=[code(z,[str(s) for s in P[g]],x) if z else 1-x['suf'] for z,g,x in zip(J['fill'],G,X)];out[B,'code']=p;l,h=boot(lambda I:ba(p,I));print('code '+' '.join(f'{k} {v:5.1f}' for k,v in met(p,Y).items())+f' [{l:.0f};{h:.0f}] | số bước TB {sum(map(len,P.values()))/len(P):.1f}')
print('\nChênh BA (bootstrap theo cặp/câu)')
def d(a,b):
    if a in out and b in out:l,h=boot(lambda I:ba(out[a],I)-ba(out[b],I));A=list(range(len(X)));print(f'{a} − {b}: {ba(out[a],A)-ba(out[b],A):+.1f} [{l:+.1f};{h:+.1f}]')
for B in('claude','codex','qwen3.5_4b','gemma3_4b','gemma3_12b'):
    for c in('evi','fill','code'):d((B,c),(B,'ans'))
for c in('ans','evi','fill','code'):d(('gemma3_12b',c),('gemma3_4b',c));d(('claude',c),('qwen3.5_4b',c))
print('\nMốc:');K=[len(x['frag']) for x in X];W=[sum(len(f.split()) for f in x['frag']) for x in X]
ov=[len(set(nm(x['q']))&set(nm(' '.join(x['frag']))))/len(set(nm(x['q']))) for x in X];st=[int(any(has(x['cand'],f) for f in x['frag'])) for x in X]
for n,s in(('số mảnh',K),('độ dài',W),('trùng từ với câu hỏi',ov),('đáp án có trong mảnh',st)):print(f'  {n}: AUROC {auc(s,Y):.1f}')
print('  luôn nhận / luôn bác: BA 50; luôn bác TPR 100 FPR 100, luôn nhận 0 0')
