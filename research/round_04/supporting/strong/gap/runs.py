"""CITE, RENAME, EXT2, BIND bằng Claude. python3 gap/runs.py PHẦN"""
import json,sys,re,random,os;PART=sys.argv[1];sys.path[:0]=['.','gap','../actions','../verify'];sys.argv=['x','claude','0'];import jr1 as X,gap_oracle as O
from join2 import canon,join
from concurrent.futures import ThreadPoolExecutor
C=O.C;D={r['id'][:]:r for r in X.U.D};M=lambda:dict(tin=0,tout=0,calls=0);TOT=M()
def go(L):   # L: hàm
    with ThreadPoolExecutor(4) as e:return list(e.map(lambda f:f(),L))
ph=lambda p:re.sub(r'#(\d+)',r'[answer of step \1]',p)
def tab(c,T,pl):
    s='';n=0
    for i,p in enumerate(pl,1):
        s+=f'Step {i}: {ph(p)}\n';R=[t for t in T if t[0]==i]
        for t in R:n+=1;s+=f'  [{n}] {t[1]} | {t[2]}\n'
        if not R:s+='  (nothing found)\n'
    return s
if PART=='cite':
    def f(c):
        s="Facts found in a document, as numbered rows (entity | value) under each step:\n"+tab(c,c['table'],c['plan'])+f"\nQuestion: {c['question']}\n\nGive the answer the facts best support. Then say how you got each step's value. For each step write one line: step number | value | source, where source is the row number(s) that state it, or K if you used your own general knowledge, or G if you guessed because no row connects. Be strict: a row counts only if it is about the right entity.\nReply as:\nANSWER: <shortest answer>\n1 | ... | ...\nand so on."
        a=X.f(s,TOT);v=(re.search(r'ANSWER:\s*(.*)',a) or [0,''])[1].strip(' *');src=[m[1].strip() for m in re.finditer(r'^\s*\**\d+\**\s*\|[^|\n]*\|\s*(.*)$',a,re.M)];return c['n'],v,src,O.ok(v,c),a
    R=go([lambda c=c:f(c) for c in C]);json.dump(R,open('gap/cite.json','w'),ensure_ascii=False,indent=1)
    for n,v,s,o,_ in R:print(n,'đúng' if o else 'SAI',v[:45],'|',s,'| chú giải',O.E[n])
    al=[r for r in R if r[3]];print('đúng',len(al),'| mọi chặng có dòng',sum(all(re.match(r'\D{0,3}\d',x) for x in r[2]) for r in al),'| có K',sum(any(re.search(r'\bK\b',x) for x in r[2]) for r in al),'| có G',sum(any(re.search(r'\bG\b',x) for x in r[2]) for r in al))
if PART=='rename':
    # thay nhất quán ở câu hỏi, kế hoạch và bảng; dòng cạnh tranh cùng dạng ở chặng cuối
    RN={1:([('Violante','Ombrelia'),('Titian','Aldo Verrani'),('Venice','Casmora'),('22 times (between 1361 and 1528)','19 times (between 1361 and 1528)')],'19',(3,'Brisola','27 times (between 1402 and 1533)')),
        2:([('Southeast Library','Northfield Library'),('Ralph Rapson','Edwin Harkell'),('Minneapolis','Tarrowby'),('Mississippi River','Oskawin River'),('Treaty of Paris','Treaty of Velmar')],'Treaty of Velmar',(4,'Potomac River','Treaty of Hadwick')),
        11:([('Piedratajada','Villarenco'),('Zaragoza','Mondevar'),('Palau de la Generalitat','Palau de la Senyoria'),('Barcelona','Calvira'),('Martin','Berengar'),('15th century','13th century')],'13th century',(3,'Palau de la Senyoria in Montsol','16th century')),
        12:([("Sonata pian'e forte","Canzona lunga"),("Sonata pian' e forte","Canzona lunga"),('Giovanni Gabrieli','Pietro Alvanesi'),('Venice, northern Italy','Casmora, northern Italy'),('Rio di Palazzo','Rio di Fontego')],'Rio di Fontego',(3,'Bridge of Sighs','Brisola, northern Italy (over the Rio Scuro)'))}
    J=[]
    for n,(mp,g,cp) in RN.items():
        c=C[n-1]
        def sub(s):
            for a,b in mp:s=s.replace(a,b)
            return s
        for cond in('thật','hư cấu','hư cấu+cạnh tranh','thật+cạnh tranh'):
            fic='hư' in cond;h=sub if fic else (lambda s:s);T=[(t[0],h(t[1]),h(t[2]),t[3]) for t in c['table']]+([(*cp,9)] if 'cạnh' in cond else []);G=[g] if fic else c['answers']+(['Rio di Palazzo'] if n==12 else [])
            for sd in range(3):
                S=T[:];random.Random(sd).shuffle(S)
                def f(c=c,S=S,h=h,G=G,cond=cond,sd=sd,n=n):
                    s="Facts found in a document, as (entity | value) under each step:\n"+tab(c,S,[h(p) for p in c['plan']])+f"\nQuestion: {h(c['question'])}\n\nAnswer with the shortest possible answer. If the facts do not state it directly, give the answer they best support.\nAnswer:"
                    a=X.f(s,TOT);z=a.split('\n')[0];return n,cond,sd,z[:110],any(canon(g) in canon(z.replace('(',' ').replace(')',' ')) for g in G)
                J.append(f)
    R=go(J);json.dump(R,open('gap/rename.json','w'),ensure_ascii=False,indent=1)
    for cond in dict.fromkeys(r[1] for r in R):print(cond,{n:sum(r[4] for r in R if r[0]==n and r[1]==cond) for n in RN},'/3 | tổng',sum(r[4] for r in R if r[1]==cond),'/12')
    for r in R:
        if r[2]==0:print(r)
if PART in('ext2','ext2b'):
    J=[]
    for c in C if PART=='ext2' else []:
        r=D[c['id']];ix=X.L.IX(r['context']);N=len(ix.P);ln=[len(p) for p in ix.P];tot=sum(ln);acc=0;ch={}
        for j in range(N):ch.setdefault(min(3,int(4*acc/tot)),[]).append(j);acc+=ln[j]
        st='\n'.join(f"{i}. {re.sub(r'#(\d+)','[any]',p)}" for i,p in enumerate(c['plan'],1));num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl]
        for z,I in ch.items():
            def f(c=c,I=I,st=st,z=z,ix=ix):
                a=X.f("Text:\n"+'\n\n'.join(ix.P[j] for j in I)+f"\n\nRelations to look for, where [any] stands for any entity:\n{st}\n\nList every fact in the text that states one of these relations, for whatever entity it is about. Also list indirect evidence: when the text does not state the relation but suggests it for some entity, write that line too and mark it suggested. One per line: relation number | entity the fact is about | value | stated or suggested. Write NONE if there is none.",TOT);o=[]
                for l in a.splitlines():
                    p=[x.strip(' *`') for x in l.strip().strip('|').split('|')]
                    if len(p)==4 and re.fullmatch(r'\d+\.?',p[0]):o.append((int(p[0].strip('.')),p[1],p[2],z,'sug' in p[3].lower()))
                return c['n'],o
            J.append(f)
        for i,e in enumerate(O.E[c['n']],1):
            if e in 'IW':
                d=num.index(int(r['hops'][i-1]['doc']));I=next(I for I in ch.values() if d in I);s=re.sub(r'#(\d+)',lambda m:c['gold'][int(m[1])-1],c['plan'][i-1])
                def f(c=c,I=I,s=s,i=i,ix=ix):
                    base="Text:\n"+'\n\n'.join(ix.P[j] for j in I)+f"\n\nQuestion: {s}\n\n";a=X.f(base+"Answer from the text with the shortest possible answer. If the text does not state it directly, give the answer it best supports. Write NONE only if the text gives no basis for any answer.\nAnswer:",TOT).split('\n')[0];b=X.f(base+"Answer from the text only, with the shortest possible answer. Write NONE if the text does not state it.\nAnswer:",TOT).split('\n')[0];return c['n'],('bind',i,a[:80],b[:80],c['gold'][i-1])
                J.append(f)
    R=go(J);json.dump(R,open('gap/ext2.json','w'),ensure_ascii=False,indent=1)
    from gap_oracle import E
    T={c['n']:[t for n,o in R if n==c['n'] and o and o[0]!='bind' for t in o] for c in C};B=[(n,*o) for n,o in R if o and o[0]=='bind'];m=X.U.same;hit=[]
    for n,_,i,a,b,g in sorted(B):
        c=C[n-1];u=c['gold'][i-2] if i>1 else c['plan'][0];e2=[t for t in T[n] if t[0]==i and m(t[2],g) and (m(t[1],u) or i==1)];hit.append((bool(e2),m(X.Y(a) if 0 else re.sub(r'\([^)]*\)?','',a),g),m(re.sub(r'\([^)]*\)?','',b),g)));print(n,'chặng',i,u[:25],'→',g,'| EXT2',[t[1:3]+t[4:] for t in e2][:1],'| BIND đoán',a[:40],'| BIND chặt',b[:30])
    k=len(hit);old=sum(len(c['table']) for c in C);new=sum(map(len,T.values()));print('cạnh ngụ ý',k,'| EXT2 bắt',sum(h[0] for h in hit),'| BIND đoán',sum(h[1] for h in hit),'| BIND chặt',sum(h[2] for h in hit),'| bảng',old,'→',new,'trong đó suggested',sum(t[4] for v in T.values() for t in v))
if PART=='ext3':
    J=[]
    for c in C:
        r=D[c['id']];ix=X.L.IX(r['context']);N=len(ix.P);ln=[len(p) for p in ix.P];tot=sum(ln);acc=0;ch={}
        for j in range(N):ch.setdefault(min(3,int(4*acc/tot)),[]).append(j);acc+=ln[j]
        st='\n'.join(f"{i}. {re.sub(r'#(\d+)','[any]',p)}" for i,p in enumerate(c['plan'],1))
        for z,I in ch.items():
            def f(c=c,I=I,st=st,z=z,ix=ix):
                a=X.f("Text:\n"+'\n\n'.join(ix.P[j] for j in I)+f"\n\nQuestions, where [any] is a blank that stands for any entity:\n{st}\n\nFor every entity that can fill the blank so that the text states the answer, write one line: question number | what fills [any], only the entity name itself | the answer. If a question has no [any], write - in the second column and answer it only for the entity the question names. Write NONE if there is none.",TOT);o=[]
                for l in a.splitlines():
                    p=[x.strip(' *`') for x in l.strip().strip('|').split('|')]
                    if len(p)==3 and re.fullmatch(r'\d+\.?',p[0]):o.append((int(p[0].strip('.')),p[1],p[2],z))
                return c['n'],o
            J.append(f)
    R=go(J);T={c['n']:[list(t) for n,o in R if n==c['n'] for t in o] for c in C};json.dump(T,open('gap/ext3.json','w'),ensure_ascii=False,indent=1);u=h=0
    for c in C:
        P=[dict(refs=[int(x) for x in re.findall(r'#(\d+)',p)],text='zzz' if '#' not in p else p) for p in c['plan']];rows=[(t[0],'zzz' if not P[t[0]-1]['refs'] else t[1],t[2],t[3]) for t in T[c['n']] if 1<=t[0]<=len(P)];o=join(P,rows);g=[a for a in o['answers'] if O.ok(a,c)];s='đúng' if g and len(g)==len(o['answers']) else 'mơ hồ' if g else 'sai' if o['answers'] else f"đứt@{o['cut']}";u+=s=='đúng';h+=bool(g);print(c['n'],s,sorted(o['answers'])[:4],'| cũ',len(c['table']),'mới',len(rows),'| chú giải',O.E[c['n']],[t[1:3] for t in rows if t[0]==o['cut']][:3])
    print('EXT3 duy nhất đúng',u,'chứa đúng',h)
print('gọi',TOT)
