"""Phân tích ST-1: đường đánh đổi đúng–chi phí của các luật dừng TOÀN CỤC. python3 an_st.py
S0 trần k vòng · S1 đếm vòng hụt · S2 đáp án lặp lại m lần (kiểu TASR, không có biên logit) · S3 LLM bảo đủ (J) · SA học P(đang đúng) rồi đặt ngưỡng · SB cùng đặc trưng, học GIÁ TRỊ đọc tiếp (dừng tối ưu bằng hồi quy, kiểu Longstaff–Schwartz) rồi trừ chi phí · Oracle: vòng đúng đầu tiên.
Mọi luật trả lời bằng cùng một lượt E tại lúc dừng. Chi phí = token đọc thật của kho + token lead mới mỗi vòng (cả hai ước theo ký tự/3,75, coi tiền tố đã cache) + lượt hỏi phụ luật cần (token thật) + một lượt E cuối. SA, SB học chéo 5 phần theo câu."""
import json,random,os,sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../parser_pilot'))
from collections import defaultdict
def solve(M):
    d=len(M)
    for a in range(d):
        p=max(range(a,d),key=lambda r:abs(M[r][a]));M[a],M[p]=M[p],M[a]
        for r in range(d):
            if r!=a:f=M[r][a]/M[a][a];M[r]=[u-f*z for u,z in zip(M[r],M[a])]
    return [M[a][d]/M[a][a] for a in range(d)]
def ridge(X,Y,l2=2.):
    d=len(X[0]);M=[[0.]*(d+1) for _ in range(d)]
    for x,y in zip(X,Y):
        for a in range(d):
            for b in range(d):M[a][b]+=x[a]*x[b]
            M[a][d]+=x[a]*y
    for a in range(1,d):M[a][a]+=l2
    M[0][0]+=1e-9;return solve(M)
dot=lambda w,x:sum(a*b for a,b in zip(w,x))
# S: câu -> list trạng thái theo vòng {y, x(đặc trưng, x[0]=1), c(chi phí vòng), pc(chi phí hỏi phụ), dry, same, dec}
def fold(S,seed=0):I=sorted(S);random.Random(seed).shuffle(I);return {i:k%5 for k,i in enumerate(I)}
def learn_A(S,I):return ridge([z['x'] for i in I for z in S[i]],[z['y'] for i in I for z in S[i]])
HT=[]
def learn_B(S,I,lam,it=60):   # q(x)=E[giá trị nếu đọc tiếp rồi theo luật hiện hành − giá trị dừng ngay]
    w=None
    for _ in range(it):
        X=[];Y=[]
        for i in I:
            s=S[i];v=s[-1]['y']
            for t in range(len(s)-2,-1,-1):
                q=v-lam*(s[t+1]['c']+s[t+1]['e']+s[t+1]['j']);X.append(s[t]['x']);Y.append(q-s[t]['y']);v=q if w is None or dot(w,s[t]['x'])>0 else s[t]['y']
        n=ridge(X,Y)
        rs=max(abs(a-b) for a,b in zip(w,n)) if w else 9.
        if w:n=[a+(b-a)/max(1,_-7) for a,b in zip(w,n)]
        if w and max(abs(a-b) for a,b in zip(w,n))<1e-6:break
        if _<it-1:w=n
    HT.append(rs);return w
def first(s,f):return next((t for t in range(len(s)) if f(t)),len(s)-1)
def cost(s,k,p):   # p=(hỏi E mỗi vòng, hỏi J mỗi vòng). c: token đọc + token lead mới trong vòng (ước theo ký tự); e, j: token thật
    return sum(z['c']+p[0]*z['e']+p[1]*z['j'] for z in s[:k+1])+(0 if p[0] else s[k]['e'])
def families(S,lams):
    F=fold(S);f={};tr={q:[i for i in S if F[i]!=q] for q in range(5)}
    f['S0 trần vòng']=[({i:min(k,len(S[i]))-1 for i in S},(0,0)) for k in range(1,17)]
    f['S1 đếm hụt']=[({i:first(S[i],lambda t:S[i][t]['dry']>=m) for i in S},(0,0)) for m in [*range(1,9),99]]
    f['S2 đáp án lặp']=[({i:first(S[i],lambda t:S[i][t]['same']>=m) for i in S},(1,0)) for m in [*range(1,7),99]]
    if all('dec' in z for s in S.values() for z in s):f['S3 LLM bảo đủ']=[({i:first(S[i],lambda t:t+1>=k or sum(z['dec']=='STOP' for z in S[i][:t+1])>=m) for i in S},(0,1)) for m,k in((1,3),(1,6),(1,16),(2,6),(2,16),(3,16),(99,99))]
    hj=int(all('dec' in z for s in S.values() for z in s));A={q:learn_A(S,tr[q]) for q in tr};f['SA đủ chưa']=[({i:first(S[i],lambda t:dot(A[F[i]],S[i][t]['x'])>=th) for i in S},(1,hj)) for th in[q/40 for q in range(0,41)]+[9]]   # lưới ngưỡng cố định, không lấy phân vị từ tập kiểm
    f['SB đáng đọc không']=[]
    for l in list(lams):B={q:learn_B(S,tr[q],l) for q in tr};f['SB đáng đọc không'].append(({i:first(S[i],lambda t:dot(B[F[i]],S[i][t]['x'])<=0) for i in S},(1,hj)))
    for n in f:f[n].append(({i:len(S[i])-1 for i in S},(0,0)))   # MỌI họ có cùng điểm 'không dừng sớm, không hỏi phụ'
    f['ORACLE đúng lần đầu']=[({i:first(S[i],lambda t:S[i][t]['y']) for i in S},(0,0))]
    return f
def acc_at(P,B):   # bao lồi trên: trộn ngẫu nhiên các điểm của cùng họ luật; ngoài khoảng chi phí thì None
    P=sorted(set(P));h=[]
    for p in P:
        if h and p[1]<=h[-1][1]:continue
        if h and p[0]-h[-1][0]<1e-9:h.pop()
        while len(h)>1 and (h[-1][1]-h[-2][1])*(p[0]-h[-2][0])<=(p[1]-h[-2][1])*(h[-1][0]-h[-2][0]):h.pop()
        h.append(p)
    o=[];mx=max(p[0] for p in P)
    for b in B:
        if b<P[0][0] or b>mx:o.append(None);continue
        L=[p for p in h if p[0]<=b];R=[p for p in h if p[0]>b];l=L[-1];o.append(l[1] if not R else l[1]+(b-l[0])/(R[0][0]-l[0])*(R[0][1]-l[1]))
    return o
CHINH=('SB đáng đọc không','S0 trần vòng','S1 đếm hụt','SA đủ chưa')
def compare(S,lams,B=400,show=True):
    f=families(S,lams);I=sorted(S);T={n:[{i:(cost(S[i],s[i],p),S[i][s[i]]['y']) for i in I} for s,p in f[n]] for n in f};full=sum(cost(S[i],len(S[i])-1,(0,0)) for i in I)/len(I)
    pt=lambda n,J:[(sum(x[i][0] for i in J)/len(J),sum(x[i][1] for i in J)/len(J)) for x in T[n]]
    G0=[full*g/20 for g in range(4,19)];a={n:pt(n,I) for n in f};G=[g for g in G0 if all(g>=1.15*min(p[0] for p in a[n]) and acc_at(a[n],[g])[0] is not None for n in CHINH)]
    if len(G)<4:raise SystemExit(f'KHÔNG ĐỦ mức chi phí chung ({len(G)}<4), không phân tích')
    r=random.Random(0);BS=[r.choices(I,k=len(I)) for _ in range(B)];at={n:acc_at(a[n],G) for n in f};fj=[sum(cost(S[i],len(S[i])-1,(0,0)) for i in J)/len(J)/full for J in BS];bt={n:[acc_at(pt(n,J),[g*q for g in G]) for J,q in zip(BS,fj)] for n in f if n[0]=='S'};O={}   # ngân sách là tỉ lệ cố định của chi phí đủ trong từng mẫu
    def df(x,y):z=[p-q for p,q in zip(x,y) if p is not None and q is not None];return 100*sum(z)/len(z) if len(z)>=4 and [p is not None and q is not None for p,q in zip(x,y)]==[p is not None and q is not None for p,q in zip(at[u],at[v])] else None   # lưới ngân sách cố định cho mọi mẫu bootstrap
    for u,v in(('SB đáng đọc không','S0 trần vòng'),('SB đáng đọc không','S1 đếm hụt'),('SB đáng đọc không','SA đủ chưa'),('SB đáng đọc không','S2 đáp án lặp'),('SB đáng đọc không','S3 LLM bảo đủ'),('S1 đếm hụt','S0 trần vòng'),('S2 đáp án lặp','S0 trần vòng'),('S3 LLM bảo đủ','S0 trần vòng'),('SA đủ chưa','S0 trần vòng')):
        if u not in f or v not in f:continue
        m=df(at[u],at[v]);z=[df(x,y) for x,y in zip(bt[u],bt[v])];mat=sum(x is None for x in z);z=sorted(x for x in z if x is not None)
        if m is None or len(z)<.9*B:
            if u in CHINH and v in CHINH:raise SystemExit(f'KHÔNG so được {u} với {v}')
            print(f'  (bỏ qua {u} − {v}: thiếu mức chi phí chung)') if show else None;continue
        O[u,v]=(m,z[len(z)//40],z[-len(z)//40])
    if show:
        print(f'{len(S)} câu, chi phí đủ {full:.0f} token/câu; mức chi phí xét: {[round(g/full,2) for g in G]}')
        print('  SB hội tụ: sai lệch hệ số TRƯỚC giảm tốc ở vòng lặp cuối, lớn nhất %.1e (CI có điều kiện trên mô hình đã khớp, không học lại trong bootstrap)'%max(HT[-5*len(lams):]))
        for n in f:print(f'  {n:22s}',' '.join(f'{c/full:.2f}:{100*y:.0f}' for c,y in sorted(a[n])))
        for k,v in O.items():print(f'  đúng ở cùng chi phí, {k[0]} − {k[1]}: %+.1f điểm [%+.1f;%+.1f]'%v)
    return O
def verdict(O):
    c=[O.get(('SB đáng đọc không',n)) for n in('S0 trần vòng','S1 đếm hụt','S2 đáp án lặp','S3 LLM bảo đủ')]
    k1='CHƯA KẾT LUẬN: thiếu mốc' if None in c else 'ĐI TIẾP' if all(x[0]>=2 and x[1]>0 for x in c) else 'BỎ luật học (đặc trưng này)' if any(x[2]<2 for x in c) else 'CHƯA KẾT LUẬN'
    d=O['SB đáng đọc không','SA đủ chưa'];k2='tương đương trong ±2 điểm' if d[1]>-2 and d[2]<2 else 'B hơn A' if d[1]>0 else 'A hơn B' if d[2]<0 else 'CHƯA KẾT LUẬN';return k1,k2
def load():
    from est import tk,jac,V
    H=os.path.dirname(os.path.abspath(__file__));rd=lambda a:{(x['id'],x['t']):x for x in map(json.loads,open(f'{H}/st_{a}.jsonl'))};E=rd('E');J=rd('J');P=rd('P');from run import norm,answer;from replay import scores
    X7=json.load(open(f'{H}/exh_flags.json'));O=json.load(open(f'{H}/rounds.json'));Eg={(e:=json.loads(l))['id']:e for l in open(f'{H}/../parser_pilot/e2.jsonl')};S={}
    miss=[(o['id'],t) for o in O for t in range(1,len(o['R'])+1) if (o['id'],t) not in E or (o['id'],t) not in J or (o['id'],t) not in P]
    if miss:raise SystemExit(f'THIẾU {len(miss)} trạng thái, không phân tích')
    for nm,v in(('J không đọc được quyết định',sum(x['dec'] is None for x in J.values())/len(J)),*[(f'{n} bị cắt vì hết độ dài',sum(x['why']=='length' for x in X.values())/len(X)) for n,X in(('E',E),('J',J),('P',P))]):
        print(f'{nm}: {100*v:.1f}%')
        if v>.05:raise SystemExit('KHÔNG HỢP LỆ: >5%')
    ok=[E[o['id'],len(o['R'])]['pred'].strip()==__import__('run').answer(Eg[o['id']]['F']['out']).strip() for o in O];print(f'Kiểm hợp lệ: đáp án vòng cuối trùng nhánh F của E2: {sum(ok)}/{len(ok)}')
    if sum(ok)<.95*len(ok):raise SystemExit('KHÔNG HỢP LỆ: <95%')
    for o in O:
        led=set();dry=same=0;pp=None;sq=[];s=[];qt=''
        for t,r in enumerate(o['R']):
            e=E[o['id'],t+1];n=set(r['led'])-led;led|=n;dry=0 if n else dry+1;a=norm(e['pred']);same=same+1 if a==pp and a!='no answer found' else 0;pp=a;q=tk(r['q']);sm=max([jac(q,x) for x in sq],default=0);sq.append(q);qt+=' '+norm(' '.join(str(d.get('evidence')) for d in Eg[o['id']]['A']['rounds'][t]['found'].values()));j=J.get((o['id'],t+1))
            z=dict(y=e['strict'],c=o['rtok']+o['ltok'][t],e=e['pin']+e['pout'],j=j['pin']+j['pout'],dry=dry,same=same);
            if j:z['dec']=j['dec']
            z['x']=[1.,min(t,8)/8,min(dry,4)/4,min(same,3)/3,sm,max(x['loc'] for x in V[o['id'],t]),min(len(led),8)/8,float(bool(a) and f' {a} ' in qt+' '),float(a=='no answer found'),float(X7[o['id']][t])]+([float(j['dec']=='STOP')] if j else []);s.append(z)
        S[o['id']]=s
    return S
if __name__=='__main__':
    S=load();c0=sum(z['c'] for s in S.values() for z in s)/sum(map(len,S.values()));O=compare(S,[k/c0 for k in(0,.002,.005,.01,.02,.03,.05,.08,.12,.2)]);print('PHÁN QUYẾT K1, K2:',*verdict(O),sep='\n  ')
    H=os.path.dirname(os.path.abspath(__file__));Az={o['id']:o['strict0'] for o in json.load(open(f'{H}/rounds.json'))}   # strict0: chấm bằng answer(trace), bỏ quy tắc cứu đáp án dựa vào vàng
    def ci(D,B=2000):r=random.Random(0);z=sorted(100*sum(r.choices(D,k=len(D)))/len(D) for _ in range(B));return 100*sum(D)/len(D),z[B//40],z[-B//40]
    # K0: dùng đáp án riêng của PARSER nếu nó tự trả lời trước trần; nếu chạm trần thì trả lời từ mảnh (E)
    St={o['id']:(len(o['R']),o['status']) for o in json.load(open(f'{H}/rounds.json'))}
    for k in(4,5,6,8,16):
        D=[((Az[i] if St[i][1]=='answered' and St[i][0]<=k else S[i][min(k,len(S[i]))-1]['y'])-Az[i]) for i in S];v=ci(D);tk=1-sum(sum(z['c'] for z in s[:k]) for s in S.values())/sum(z['c'] for s in S.values() for z in s);print(f'K0 trần {k} + ép trả lời − PARSER: %+.1f [%+.1f;%+.1f] điểm; token đọc −{100*tk:.0f}%%'%v+('  → '+('GIỮ LÀM MỐC MẠNH' if v[1]>-3 else 'KHÔNG' if v[2]<-3 else 'CHƯA KẾT LUẬN') if k==6 else ''))
    if os.path.exists(f'{H}/st_P.jsonl'):
        P={(x['id'],x['t']):x for x in map(json.loads,open(f'{H}/st_P.jsonl'))};E={(x['id'],x['t']):x for x in map(json.loads,open(f'{H}/st_E.jsonl'))};D=[P[k]['strict']-E[k]['strict'] for k in E if k[1]==E[k]['T']];r=random.Random(0);z=sorted(100*sum(r.choices(D,k=len(D)))/len(D) for _ in range(2000));m=100*sum(D)/len(D);print('K3 mở nguyên đoạn − mảnh trích, vòng cuối: %+.1f [%+.1f;%+.1f] →'%(m,z[50],z[-50]),'PHÁT TRIỂN' if m>=3 and z[50]>0 else 'BỎ' if z[-50]<3 else 'CHƯA KẾT LUẬN')
