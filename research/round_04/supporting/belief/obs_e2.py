"""Đo mô hình quan sát của reader trên log E2 nhánh A (CPU, chỉ đọc). python3 obs_e2.py LO HI
Đơn vị: (câu, đoạn vàng g, vòng t). Reader đã đọc MỌI chunk ở mọi vòng nên có đủ kết cục, không có thiên lệch chọn chunk.
det  = trong phản hồi THÔ của chunk chứa g có câu trích khớp g (chưa xét việc PARSER có đánh rơi nó hay không).
nêu tên = tiêu đề của g (bỏ ngoặc) có nguyên cụm trong truy vấn. Không dùng để quyết định gì, chỉ để mô tả."""
import sys,os,json,re,random,math
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../arch_pilot',H+'/../parser_pilot']
P7=sys.argv[1]=='p7';LO,HI=(0,0) if P7 else (int(sys.argv[1]),int(sys.argv[2]))   # 'p7 [file]': log 112K
import p8_closed as P8
from run import norm,parse_sub
os.chdir(H);PP=H+'/../parser_pilot'
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{PP}/data/{s}_100.json'))}
from itertools import islice
E=[json.loads(l) for l in islice(open(PP+'/e2.jsonl'),LO,HI)]
if P7:
    CT={r['index']:r['context'] for r in json.load(open(H+'/../arch_pilot/data_2wiki_800.json'))};IDX={r['index']:r['evidence_idx'] for r in json.load(open(H+'/../arch_pilot/data_2wiki_800.json'))};E=[]
    for l in open(sys.argv[2] if len(sys.argv)>2 else H+'/../arch_pilot/p7.jsonl'):
        r=json.loads(l);ps=[p.strip() for p in re.split(r'(?:^|\n)Document \d+:\n',CT[r['id']]) if p.strip()];ei=IDX[r['id']];ei=ei if isinstance(ei,list) else eval(ei);E.append(dict(id=r['id'],gp=[ps[int(g)] for g in ei],A=dict(rounds=r['rounds'])))
    LO,HI='p7',''
z=lambda x:re.sub(r'\W','',x.lower())
def cov(t,p):   # câu trích khớp đoạn: mảnh ≥5 từ nguyên văn (bỏ dấu câu, dấu cách)
    if re.match(r'\W*unknown',t,re.I): return False
    d=parse_sub(t);ev=str((d or {}).get('evidence') or '');Z=z(p)
    return any(len(f.split())>=5 and z(f) in Z for f in re.split(r'\.\.\.|…|\\n|\n|"',re.sub(r'Paragraph \d+:','',ev)))
strip=lambda p:re.sub(r'^Paragraph \d+: ','',p).strip()
G=[];CH=[];FP=[0,0]
for e in E:
    ix=P8.IX(CT[e['id']]);P=[strip(b) for _,b in ix.fl];R=e['A']['rounds'];g=[next((j for j,p in enumerate(P) if p==x.strip()),None) for x in e['gp']]
    if None in g or not g: continue
    n=len(ix.K);got=set();so=set();sl=set();sil=[0]*n;hist=[0]*n
    for t,r in enumerate(R):
        S=ix(r['q']);o=sorted(range(len(P)),key=lambda j:-S[j]);non=[not re.match(r'\W*unknown',x,re.I) for x in r['raw']];mx=max(S) or 1
        # sổ nguồn: đoạn bất kỳ đã có câu trích trỏ tới (không dùng nhãn vàng)
        cs=[max([S[j] for j in range(len(P)) if ix.fl[j][0]==c and j not in so] or [0])/mx for c in range(n)];loc=[max([S[j] for j in range(len(P)) if ix.fl[j][0]==c and j not in sl] or [0])/mx for c in range(n)];tho=[max(S[j] for j in range(len(P)) if ix.fl[j][0]==c)/mx for c in range(n)]
        for j in g:
            c=ix.fl[j][0];tl=re.sub(r'\(.*?\)','',P[j].split('\n')[0]).strip();nm=f' {norm(tl)} ' in f" {norm(r['q'])} "
            G.append(dict(id=e['id'],t=t,g=j,q=r['q'],det=cov(r['raw'][c],P[j]),non=non[c],ten=nm,hang=o.index(j)+1,da=j in got))
        miss=[j for j in g if j not in got]
        for c in range(n):
            if not any(ix.fl[j][0]==c for j in g): FP[0]+=non[c];FP[1]+=1
            CH.append(dict(miss=bool(miss),loc=loc[c],q=r['q'],non=int(non[c]),id=e['id'],t=t,c=c,y=int(any(ix.fl[j][0]==c for j in miss)),det=int(any(ix.fl[j][0]==c and cov(r['raw'][c],P[j]) for j in miss)),bm=cs[c],tho=tho[c],sil=sil[c],hist=hist[c]))
        for c in range(n): sil[c]+=not non[c];hist[c]+=non[c]
        so|={j for j in range(len(P)) if non[ix.fl[j][0]] and cov(r['raw'][ix.fl[j][0]],P[j])}
        sl|={j for j in range(len(P)) if non[ix.fl[j][0]] and not re.search('[uU]nknown',r['raw'][ix.fl[j][0]]) and cov(r['raw'][ix.fl[j][0]],P[j])}   # sổ theo đúng những gì lead PARSER nhận được
        got|={j for j in g if cov(r['raw'][ix.fl[j][0]],P[j])}
def ci(rows,f,B=2000):   # tỉ lệ + bootstrap theo câu
    d={}
    for x in rows: d.setdefault(x['id'],[]).append(f(x))
    K=list(d);R=random.Random(0);b=[]
    for _ in range(B):
        s=[v for k in R.choices(K,k=len(K)) for v in d[k]];b.append(sum(s)/len(s))
    b.sort();a=[f(x) for x in rows];return f'{100*sum(a)/len(a):5.1f}% [{100*b[B//40]:.0f};{100*b[-B//40]:.0f}] n={len(a)}, {len(K)} câu'
D=lambda x:x['det']
def show(t,rows,f=D): print(f'{t:62s}',ci(rows,f) if len({x["id"] for x in rows})>=5 else f'quá ít ({len(rows)})')
if __name__=='__main__':
    N=[x for x in G if not x['da']];print(f'### câu {LO}–{HI}: {len({x["id"] for x in G})} câu có đủ đoạn vàng, {len(G)} (đoạn vàng × vòng)\n1. ĐỘ NHẠY d = P(trích được | chunk có đoạn CÒN THIẾU)')
    show('tất cả',N);show('  truy vấn nêu tên đoạn',[x for x in N if x['ten']]);show('  không nêu tên',[x for x in N if not x['ten']])
    for a,b in((1,1),(2,5),(6,20),(21,999)): show(f'  hạng BM25 {a}–{b}',[x for x in N if a<=x['hang']<=b])
    show('  chunk im lặng khi hụt: P(Unknown | hụt)',[x for x in N if not x['det']],lambda x:not x['non'])
    print(f'2. BÁO DƯƠNG GIẢ: P(phản hồi khác Unknown | chunk không có đoạn vàng nào) {100*FP[0]/FP[1]:.1f}% n={FP[1]}')
    pr={(x['id'],x['g'],x['t']):x for x in G};A=[]
    for x in N:
        if x['t']>0: p=pr[x['id'],x['g'],x['t']-1];wa,wb=set(norm(p['q']).split()),set(norm(x['q']).split());A.append(x|dict(tr=p,gan=len(wa&wb)/len(wa|wb)))
    print('3. ĐỌC LẠI: P(trích được ở vòng t | mọi vòng trước đều hụt)')
    show('mọi vòng ≥2',A);show('vòng 1 (mốc, chưa hụt lần nào)',[x for x in N if x['t']==0])
    for a,b,n in((0,.34,'truy vấn đổi nhiều (Jaccard <1/3)'),(.34,.67,'đổi vừa'),(.67,1.01,'gần như cũ (≥2/3)')): show('  '+n,[x for x in A if a<=x['gan']<b])
    show('  vừa được nêu tên (vòng trước chưa nêu)',[x for x in A if x['ten'] and not x['tr']['ten']]);show('  đã nêu tên ở vòng trước, vẫn nêu',[x for x in A if x['ten'] and x['tr']['ten']]);show('  chưa bao giờ... vẫn không nêu tên',[x for x in A if not x['ten']])
    print('   cùng mức hạng BM25: hụt trước đó có hạ xác suất không? (vòng 1 so với vòng ≥2)')
    for a,b in((1,1),(2,5),(6,999)): show(f'   hạng {a}–{b}, vòng 1',[x for x in N if x['t']==0 and a<=x['hang']<=b]);show(f'   hạng {a}–{b}, vòng ≥2',[x for x in A if a<=x['hang']<=b])
    lat={}
    for x in N:
        if x['det']: lat[x['id'],x['g']]=x['t']+1
    al={(x['id'],x['g']) for x in G};from collections import Counter
    print('4. Vòng đầu tiên trích được mỗi đoạn vàng:',dict(sorted(Counter(lat.values()).items())),'| không bao giờ',len(al)-len(lat),'/',len(al))
    json.dump(dict(G=G,CH=CH),open(f'obs_{LO}_{HI}.json','w'),ensure_ascii=False)
