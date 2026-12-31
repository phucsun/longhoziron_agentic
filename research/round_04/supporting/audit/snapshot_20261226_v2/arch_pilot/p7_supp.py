"""P7 BỔ SUNG (thăm dò, KHÔNG thay tiêu chí khoá). Chỉ CPU: phát lại nhiều ngân sách và chính sách trên phản hồi đã ghi.
Khác residual.py: sổ 'đã gửi' chỉ cập nhật từ lượt ĐƯỢC CHỌN. Truy vấn giữ nguyên quỹ đạo gốc → cận lạc quan, không suy ra đáp án.
python p7_supp.py [p7|e2]"""
from common import *
import math,random
from collections import Counter
s=open('p4_setreader.py').read();exec(s[s.index('def paras'):s.index('def items')])
SRC=sys.argv[1] if len(sys.argv)>1 else 'p7';J=lambda f:[json.loads(l) for l in open(f)]
if SRC=='p7':
    BY={r['index']:r for r in json.load(open('data_2wiki_800.json'))};SPD=r'(?:^|\n)Document \d+:\n';D=[]
    for o in J(os.environ.get('P7F','p7.jsonl')):
        r=BY[o['id']];ps=[p.strip() for p in re.split(SPD,r['context']) if p.strip()];D.append((o['id'],r['input'],r['context'],o['rounds'],{ps[int(g)] for g in r['evidence_idx']}))
else:
    CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{P}/data/{s}_100.json'))}
    D=[(e['id'],e['q'],CT[e['id']],e['A']['rounds'],{p.strip() for p in e['gp']}) for e in J(P+'/e2.jsonl')]
SP=r'(?:^|\n\n)(?=Paragraph \d+: )'   # chunk luôn mang nhãn Paragraph; bản đầu dùng nhãn Document cho P7 (lỗi CRITICAL, Codex 26)
STOPT=set('the a an of in and film'.split())
def bm(q,T):   # T: danh sách Counter, trả hàm điểm đã nạp idf
    n=len(T);df=Counter(w for t in T for w in t);L=sum(sum(t.values()) for t in T)/n
    return [sum(math.log(1+(n-df[w]+.5)/(df[w]+.5))*t[w]*2.5/(t[w]+1.5*(.25+.75*sum(t.values())/L)) for w in set(norm(q).split()) if t[w]) for t in T]
Q=[]
for id,q,ctx,rounds,gp in D:
    K=chunks(ctx,lambda s:len(s)/3.75,4096);B=[[x for b in re.split(SP,k) if (x:=re.sub(r'^Paragraph \d+: ','',b).strip())] for k in K];fl=[(i,p) for i,b in enumerate(B) for p in b]
    TC=[Counter(norm(k).split()) for k in K];TP=[Counter(norm(p).split()) for _,p in fl];qw=set(norm(q).split())
    br={g for g in gp if not (set(norm(g.split('\n')[0]).split())-STOPT)<=qw}   # đoạn vàng mà tiêu đề KHÔNG nằm trọn trong câu hỏi = phải bắc cầu/không gọi tên
    sq=bm(q,TP);R=[]
    for z in rounds:
        ev=[set() if re.match(r'\W*unknown\W*$',t.strip(),re.I) else paras(str((parse_sub(t) or {}).get('evidence') or ''),K[i]) for i,t in enumerate(z['raw'])]
        R.append((bm(z['q'],TC),bm(z['q'],TP),ev))
    Q.append(dict(id=id,n=len(K),ch=[i for i,_ in fl],ps=[p for _,p in fl],sq=sq,R=R,gp=gp,br=br,ct=[len(k)/3.75 for k in K]))
def best(x,sp,seen):
    b=[0]*x['n']
    for s,i,p in zip(sp,x['ch'],x['ps']):
        if p not in seen and s>b[i]: b[i]=s
    return b
def play(x,pol,f=None,al=None,rng=None):
    """f: tỉ lệ chunk mỗi truy vấn; al: đọc mọi chunk có điểm ≥ al·(điểm đầu của truy vấn khi CHƯA bỏ gì). Trả số liệu của một câu."""
    seen=set();got=set();ev=evk=0;rd=0;cold=0;touched=set();allg=set()
    cnt=[0]*x['n']
    for sc,sp,E in x['R']:
        if pol=='chunk': S=sc
        elif pol=='doan': S=best(x,sp,())
        elif pol=='phandu': S=best(x,sp,seen)
        elif pol=='phandu+cauhoi': S=[a+.5*b for a,b in zip(best(x,sp,seen),best(x,x['sq'],seen))]
        elif pol.startswith('dem'): m=max(sc) or 1;S=[s/m-float(pol[3:])*min(c,2) for s,c in zip(sc,cnt)]
        elif pol.startswith('doandem'): b=best(x,sp,());m=max(b) or 1;S=[s/m-float(pol[7:])*min(c,2) for s,c in zip(b,cnt)]
        elif pol=='ngaunhien': S=[rng.random() for _ in range(x['n'])]
        elif pol=='oracle': S=[len((e&x['gp'])-got) for e in E]
        O=sorted(range(x['n']),key=lambda i:-S[i])
        if al is None: C=O[:math.ceil(f*x['n'])]
        else: m=max(best(x,sp,())) or 1;C=[i for i in O if S[i]>=al*m and S[i]>0]
        for i,e in enumerate(E):
            allg|=e&x['gp'];h=len(e&x['gp']);ev+=h
            if i in C: evk+=h;rd+=1;cold+=x['ct'][i];touched.add(i);got|=e&x['gp']
        for i in C: seen|=E[i];cnt[i]+=bool(E[i])
    return dict(ev=ev,evk=evk,uq=len(allg),uqk=len(got),br=len(allg&x['br']),brk=len(got&x['br']),full=allg==x['gp'],fullk=got==x['gp'],ng=len(x['gp']),rd=rd,all=x['n']*len(x['R']),cold=cold,warm=sum(x['ct'][i] for i in touched),coldall=sum(x['ct'])*len(x['R']))
def table(res):
    S=lambda k:sum(r[k] for r in res);pc=lambda a,b:100*S(a)/max(1,S(b))
    return f"đọc {pc('rd','all'):3.0f}% | lượt vàng {pc('evk','ev'):3.0f} | đoạn vàng duy nhất {pc('uqk','uq'):3.0f} | tuyệt đối trên mọi đoạn vàng {pc('uqk','ng'):3.0f} | bắc cầu {pc('brk','br'):3.0f} | câu còn đủ {S('fullk')}/{S('full')} | prefill lạnh {pc('cold','coldall'):3.0f}% ấm(chunk khác nhau) {100*S('warm')/max(1,S('coldall')):3.0f}%"
def diff(a,b,k,d,n=2000):
    R=random.Random(0);I=range(len(a));g=lambda J:100*sum(a[j][k]-b[j][k] for j in J)/max(1,sum(a[j][d] for j in J));z=sorted(g(R.choices(I,k=len(I))) for _ in range(n));return f'{g(I):+.1f} [{z[n//40]:+.1f};{z[-n//40]:+.1f}]'
if __name__=='__main__':
    print(SRC,len(Q),'câu |',sum(len(x['R']) for x in Q),'truy vấn | chunk/câu',round(sum(x['n'] for x in Q)/len(Q),1),'| đoạn vàng bắc cầu',sum(len(x['br']) for x in Q),'/',sum(len(x['gp']) for x in Q),'| câu không trích được đoạn vàng nào',sum(play(x,'chunk',1)['uq']==0 for x in Q))
    rng=random.Random(0);M={}
    for pol in('ngaunhien','chunk','doan','phandu','phandu+cauhoi','oracle'):
        print('--',pol)
        for f in((.01,.05,.1,.25,.5,.75,1) if SRC=='p7' else (.1,.25,.5,.75,1)): M[pol,f]=r=[play(x,pol,f,rng=rng) for x in Q];print(f'  {100*f:3.0f}%',table(r))
    print('-- ngưỡng thích nghi (số chunk thay đổi theo truy vấn)')
    for pol in('doan','phandu'):
        for a in(.9,.7,.5,.3): print(f'  {pol} α={a}',table([play(x,pol,al=a) for x in Q]))
    print('phần dư − BM25 đoạn, đoạn vàng duy nhất (điểm, CI95 theo câu):',{f:diff(M['phandu',f],M['doan',f],'uqk','uq') for f in(.05,.1,.25,.5) if ('doan',f) in M})
    f0=.25
    for c in(.1,.3,.5,1):
        for q in('dem','doandem'): Z=[play(x,q+str(c),f0) for x in Q];print(f'  lịch sử ĐẾM {q} phạt {c} @25%:',table(Z),'| phần dư hơn',diff(M['phandu',f0],Z,'uqk','uq'))
    print('phần dư − BM25 chunk, bắc cầu:',{f:diff(M['phandu',f],M['chunk',f],'brk','br') for f in(.05,.1,.25,.5) if ('chunk',f) in M})
