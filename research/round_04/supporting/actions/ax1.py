"""AX-1 · Can thiệp ghép cặp tại CÙNG một trạng thái suy luận (quỹ đạo E2 nhánh A). Tách biệt với ST-1; cache riêng. python3 ax1.py run [LO HI]
Trạng thái mỗi câu (đúng một): vòng hụt đầu tiên (không thêm đoạn mới nào vào sổ) -> 'kẹt'; nếu không có -> vòng cuối, lúc lead muốn trả lời -> 'xong'.
A  trả lời ngay từ mảnh | O  mở nguyên văn các đoạn đã có mảnh | N  thêm CÙNG SỐ đoạn chưa thấy (BM25) | R  suy luận lại từng bước trên cùng mảnh, tối đa 1024 token
ON mở + 5 đoạn mới (chính sách cố định mạnh, tốn hơn) | C  tiếp tục như PARSER thật rồi ép trả lời (lấy từ log, không gọi model)"""
import sys,os,json,time
H=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,H)
from loop import IX,cached,oneshot_p,ANS,fnd,scores,tail,answer
STEP=(ANS[0],'Work step by step. (1) List, in order, each fact the question needs. (2) For each fact copy the supporting quote and name the entity it is about, or write MISSING. (3) Check that the names and relations chain together and that every condition in the question is respected. (4) Choose the best supported answer. Then write the final answer inside <answer>your answer</answer>.')
def state(o):
    L=set()
    for t,r in enumerate(o['R']):
        n=set(r['led'])-L;L|=n
        if not n:return t+1,'kẹt',sorted(L)
    return len(o['R']),'xong',sorted(L)
def build(o,e,ctx):
    t,s,L=state(o);ix=IX(ctx);R=e['A']['rounds'][:t];f=fnd(R);sp=lambda J,h:''.join(f'[{h}] {ix.P[j]}\n\n' for j in J)
    S=ix(' '.join([e['q'],R[-1]['q'] if R else '']+[str(d.get('answer') or '') for r in R for d in r['found'].values()]));N=[j for j in sorted(range(ix.N),key=lambda j:-S[j]) if j not in L];k=len(L)
    return t,s,L,N[:5],{'A':(f,ANS,400),'O':(sp(L,'Source passage')+f,ANS,400),'N':(sp(N[:k],'New passage')+f,ANS,400),'R':(f,STEP,1024),'ON':(sp(L,'Source passage')+sp(N[:5],'New passage')+f,ANS,400)}
def load():
    PP=H+'/../parser_pilot';CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{PP}/data/{s}_100.json'))}
    E={(e:=json.loads(l))['id']:e for l in open(PP+'/e2.jsonl')};O=json.load(open(H+'/../stopping/rounds.json'))
    for o in O:   # dựng lại nguồn bằng IX.src đã sửa; rounds.json dùng quy tắc cũ (Codex 53)
        ix=IX(CT[o['id']])
        for r,z in zip(o['R'],E[o['id']]['A']['rounds'],strict=True):r['led']=sorted(set().union(set(),*[ix.src(d,int(a[6:])) for a,d in z['found'].items()]))
    return O,E,CT
def main(lo=0,hi=10**9,llm=None,out=H+'/ax1.jsonl'):
    O,E,CT=load();llm=llm or cached(H+'/cache_ax.jsonl');done={json.loads(l)['id'] for l in open(out)} if os.path.exists(out) else set()
    with open(out,'a') as g:
        for o in O[lo:hi]:
            if o['id'] in done or not o['R']:continue
            e=E[o['id']];t,s,L,N,arms=build(o,e,CT[o['id']]);x=dict(id=o['id'],t=t,T=len(o['R']),state=s,ledger=L,new=N,gold=o['g'],arm={});t0=time.time()
            for a,(ev,tl,mx) in arms.items():
                y=llm(oneshot_p(e['q'],ev,tl),mx);p=tail(y[0]);x['arm'][a]=dict(pred=p,raw_ok=answer(y[0])!='No answer found',pin=y[1],pout=y[2],why=y[3],out=y[0])|scores(p,e['gold'])
            x['arm']['C']=dict(pred=e['F']['pred'],sub_em=e['F']['sub_em'],strict=e['F']['strict']);x['parser']=dict(pred=e['A']['pred'],strict=e['A']['strict'],sub_em=e['A']['sub_em'])
            g.write(json.dumps(x,ensure_ascii=False)+'\n');g.flush();print(o['id'],s,t,{a:v['strict'] for a,v in x['arm'].items()},round(time.time()-t0),flush=True)
if __name__=='__main__':main(*map(int,sys.argv[2:4]))
