"""Vòng kín có công tắc: mọi baseline và phương pháp đề xuất trong một mã, chỉ khác cấu hình.
python3 loop.py ARM DATA.json OUT.jsonl [LO HI]. DATA: danh sách {id,input,answers,context}. Trừ nhánh chẩn đoán T5-orac, không dùng nhãn vàng ở bất kỳ quyết định nào; nhãn chỉ để chấm cuối.
 keep : chỉ loại phản hồi reader khi CẢ phản hồi là Unknown (sửa lỗi bản gốc)
 gate : đọc chunk có u(loc,t,độ giống) >= theta thay vì mọi chunk
 T    : trần số lượt lead
 force: hết lượt thì trả lời một lượt từ sổ; nhận cả thẻ <answer> quên đóng
 open : 1 = vòng không thêm được đoạn mới -> trả nguyên văn tối đa 3 đoạn điểm cao (>=0,7 điểm đầu) CHƯA xem, kể cả khi reader không trích gì; mỗi đoạn mở một lần. 2 = bản 1, chỉ đoạn đã có mảnh (ablation)
 close: số vòng liên tiếp không có đoạn mới VÀ không còn gì để mở -> kết luận ngay từ sổ
 fo   : khi kết luận, kèm nguyên văn các đoạn có trong sổ
 look : trước khi NHẬN đáp án (một lần) và khi kết luận vì hết lượt: đưa 5 đoạn chưa xem. bm25 = theo câu hỏi + mảnh; ans = theo câu hỏi + đáp án con của reader (mốc mạnh nhất trên diag); link = đoạn của thực thể được nhắc (tiêu đề nằm trong câu hỏi/mảnh) rồi đoạn nhắc tới thực thể trong mảnh, thiếu thì bù bằng BM25 cho đủ 5; none = chỉ nhắc kiểm lại
 src  : (look) nguyên văn tối đa 5 đoạn ĐÃ trích, không truy hồi thêm. tgt = truy hồi theo mắt xích chưa vững (verify/links.py), bù bằng ans cho đủ 5
 last : như ent nhưng MỘT truy vấn: đáp án dự kiến (nếu <=12 từ), không thì đáp án con mới nhất
 orac : CHẨN ĐOÁN, dùng nhãn vàng: đoạn vàng còn thiếu đứng đầu, bù bằng truy vấn chung. Không phải phương pháp
 ent  : 3 đoạn theo TỪNG đáp án con riêng lẻ (đáp án dự kiến trước, rồi mới -> cũ, không ghép câu hỏi) + 2 đoạn theo truy vấn chung
 chk  : trước lượt xem lại, một lượt gọi liệt kê mắt xích; mã gán trạng thái và báo lại cho lead
 judge/same: dừng bằng LLM tự phán đủ / đáp án nháp lặp hai vòng (rút gọn theo ý S2G-RAG, SIM-RAG / TASR; không phải bản tái lập)"""
import sys,os,json,re,math,hashlib,time,urllib.request
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../verify',H+'/../stopping',H+'/../parser_pilot',H+'/../arch_pilot']
from run import norm,answer,strict,sub_em,calls,parse_sub,sub_prompt,lead_prompt,after,chunks,HINT
from replay import fnd,oneshot_p,ANS,JUD,dec,scores,raw
from collections import Counter
import links as V
W=json.load(open(H+'/gate.json'));SW=set('the a an of in on for and or to is was were who what when where which did do does by with from as at his her their film movie'.split())
tk=lambda q:{w for w in re.findall(r'\w+',q.lower()) if w not in SW};jac=lambda a,b:len(a&b)/max(1,len(a|b))
D=dict(keep=1,gate=0,T=16,force=0,open=0,close=0,fo=0,judge=0,same=0,look='',chk=0);ARMS={'PARSER':dict(keep=0),'B1':{},'B1F':dict(force=1),'G3':dict(gate=1),'G3F':dict(gate=1,force=1),'CAP6':dict(gate=1,force=1,T=6),'JUDGE':dict(gate=1,force=1,judge=1),'SAME':dict(gate=1,force=1,same=1),
 'MISS2':dict(gate=1,force=1,close=2),'CLOSE':dict(gate=1,force=1,open=1,close=2,fo=1),'CLOSE-v1':dict(gate=1,force=1,open=2,close=2,fo=1),'CLOSE-fo':dict(gate=1,force=1,open=1,close=2),'CLOSE-gate':dict(force=1,open=1,close=2,fo=1),
 'T5':dict(force=1,T=5),'T5-check':dict(force=1,T=5,look='none'),'T5-bm25':dict(force=1,T=5,look='bm25'),'T5-link':dict(force=1,T=5,look='link'),'T5-ans':dict(force=1,T=5,look='ans'),
 'T5-src':dict(force=1,T=5,look='src'),'T5-ent':dict(force=1,T=5,look='ent'),'T5-last':dict(force=1,T=5,look='last'),'T5-orac':dict(force=1,T=5,look='orac'),'V-state':dict(force=1,T=5,look='none',chk=1),'V-gen':dict(force=1,T=5,look='ans',chk=1),'V-tgt':dict(force=1,T=5,look='tgt',chk=1)}
class IX:
    def __init__(z,ctx):
        z.K=chunks(ctx,lambda s:len(s)/3.75,4096);z.fl=[(i,b.strip()) for i,k in enumerate(z.K) for b in re.split(r'(?:^|\n\n)(?=Paragraph \d+: )',k) if b.strip()];z.P=[re.sub(r'^Paragraph \d+: ','',b).strip() for _,b in z.fl]
        z.T=[Counter(norm(p).split()) for p in z.P];z.df=Counter(w for t in z.T for w in t);z.N=len(z.T);z.L=sum(sum(t.values()) for t in z.T)/z.N;z.n=[norm(p) for p in z.P]
    def __call__(z,q):return [sum(math.log(1+(z.N-z.df[w]+.5)/(z.df[w]+.5))*t[w]*2.5/(t[w]+1.5*(.25+.75*sum(t.values())/z.L)) for w in set(norm(q).split()) if t[w]) for t in z.T]
    def src(z,d,c):   # đoạn nguồn của một mảnh trong chunk c. Sửa 26/12 (trước khi DEV-1 chạy): bản cũ nhận mọi đoạn trùng >=1 chuỗi 5 từ, khác bản chặt ở 14% đoạn. Không đạt ngưỡng chặt thì lấy đoạn khớp nhất
        e=str(d.get('evidence') or d.get('raw_response') or '');w=norm(e).split();G=[' '.join(w[i:i+5]) for i in range(len(w)-4)] or ([' '.join(w)] if len(w)>2 else [])
        if not G:return set()
        v={j:sum(f' {g} ' in f' {z.n[j]} ' for g in G)/len(G) for j,(k,_) in enumerate(z.fl) if k==c};m=max(v.values(),default=0)
        S=[x for x in(norm(s) for s in re.split(r'\.\.\.|…|(?<=[.!?])["\s]+|"\s*[,;]?\s*"',e)) if len(x.split())>=8]   # câu trích ghép nhiều đoạn: mỗi câu >=8 từ tính riêng
        return {j for j in v if v[j]>=.6 or any(f' {x} ' in f' {z.n[j]} ' for x in S)} or {j for j in v if m and v[j]==m}
GEN=set('the a an of in on at for to and or film album song movie book band series tv episode season novel musician actor politician american british city county river state'.split())
def titles(ix):
    o=[]
    for p in ix.P:t=re.sub(r'\([^)]*\)','',p.split('\n')[0]);o.append({x for x in(norm(t),norm(t.split(',')[0])) if len(x)>=4 and any(w not in GEN and not w.isdigit() for w in x.split())})
    return o
def links(ix,q,text,seen,n=5):
    """đoạn chưa xem liên kết với bằng chứng: xuôi (tiêu đề được nhắc), rồi ngược (đoạn nhắc tên riêng có trong mảnh, không có trong câu hỏi, xuất hiện ở <=8 đoạn)"""
    if not hasattr(ix,'ti'):ix.ti=titles(ix)
    s=ix(q);by=lambda J:sorted(J,key=lambda j:-s[j]);x=f' {norm(q+" "+text)} ';qn=f' {norm(q)} ';A=set()
    F=by([j for j in range(ix.N) if j not in seen and any(f' {a} ' in x for a in ix.ti[j])])[:3]
    for m in re.finditer(r"\b[A-Z][\w'’.-]+(?:\s+(?:of|the|de|von|and)?\s*[A-Z][\w'’.-]+)*",text):
        a=norm(m[0])
        if len(a)>3 and f' {a} ' not in qn and 0<sum(f' {a} ' in f' {p} ' for p in ix.n)<=8:A.add(a)
    return list(dict.fromkeys(F+by([j for j in range(ix.N) if j not in seen and any(f' {a} ' in f' {ix.n[j]} ' for a in A)])))[:n]
def look(ix,q,text,seen,kind,n=5,ans=''):   # ans: câu hỏi + các đáp án con reader đã trả, bỏ câu trích
    if kind not in('bm25','link','ans'):return []
    s=ix(q+' '+(ans if kind=='ans' else text));B=[j for j in sorted(range(ix.N),key=lambda j:-s[j]) if j not in seen];return list(dict.fromkeys((links(ix,q,text,seen,n) if kind=='link' else [])+B))[:n]
CHK='Before your answer is accepted, {}check that every link in the chain from the question to the answer is supported and refers to the right entity. If something is missing or wrong, continue or correct it. Otherwise repeat your final answer inside <answer>your answer</answer>.'
def u(loc,t,g):return 1/(1+math.exp(-(W['b']+W['w'][0]*loc+W['w'][1]*min(t,8)/8+W['w'][2]*g)))
def tail(o):   # đáp án kể cả khi quên đóng thẻ, chỉ khi lượt này không gọi công cụ
    a=answer(o)
    if a!='No answer found' or '<answer>' not in o:return a
    return re.split(r'</?[a-z_]+>?|<\|',o[o.rfind('<answer>')+8:])[0].strip() or 'No answer found'
def run(r,arm,llm):
    c=D|ARMS[arm];ix=IX(r['context']);q0=r['input'];seq=lead_prompt(q0);R=[];L=set();op=set();sq=[];shut=0;looked=None;end='max_iter';pred='No answer found';U=Counter();prev=None
    def call(p,mx,k):y=llm(p,mx);U[k+'_n']+=1;U[k+'_in']+=y[1] or 0;U[k+'_out']+=y[2] or 0;return y[0]
    txt=lambda:' '.join(str(d.get('evidence') or d.get('raw_response') or '')+' '+str(d.get('answer') or '') for x in R for d in x['found'].values())
    chk={}
    def view(cand=''):
        ans=' '.join(str(d.get('answer') or '') for x in R for d in x['found'].values());k=c['look'];st=''
        if c['chk']:F=V.frags(R);o=call(oneshot_p(q0,V.prompt(q0,F,cand),V.VER),600,'chk');z=V.parse(o);S=V.states(z,F,ix) if z else None;chk.update(states=S,raw=None if z else o[:400],nt=0);st=V.show(S)
        J=look(ix,q0,txt(),L|op,'ans' if k in('tgt','ent','last','orac') else k,ans=ans)
        if k in('ent','last'):J=V.entity((lambda A:A if k=='ent' else [a for a in A if norm(a) not in('','unknown','none','null')][:1])(([cand] if 0<len(cand.split())<=12 else [])+[str(d.get('answer') or '')[:120] for x in R[::-1] for d in list(x['found'].values())[::-1]]),ix,L|op,J)
        if k=='src':J=sorted(L,key=lambda j:-ix(q0+' '+ans)[j])[:5]
        if k=='orac':num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];J=list(dict.fromkeys([j for h in r['hops'] if (j:=num.index(int(h['doc']))) not in L|op]+J))[:5]   # CHẨN ĐOÁN: dùng nhãn vàng
        if k=='tgt':J,chk['nt']=V.target(chk['states'],ix,L|op,J)
        op.update(J);return J,''.join(f'[Source passage] {ix.P[j]}\n\n' for j in J)+st
    def conclude():
        nonlocal looked
        if c['look'] and looked is None:J,x=view();looked=dict(first=None,shown=J,at=len(R))|({'chk':dict(chk)} if c['chk'] else {})
        else:x=''.join(f'[Source passage] {ix.P[j]}\n\n' for j in looked['shown'])+(V.show(chk.get('states')) if c['chk'] else '') if looked else ''
        return tail(call(oneshot_p(q0,x+(''.join(f'[Source passage] {ix.P[j]}\n\n' for j in sorted(L)) if c['fo'] else '')+fnd(R),ANS),400,'fin'))
    turn=0;extra=0   # lượt xem lại không tính vào trần T: trả lời lần đầu ở lượt T vẫn được xem đoạn (sửa theo Codex 53)
    while turn<c['T'] or extra:
        over=turn>=c['T'];turn+=not extra;extra=0
        o=call(seq,2048,'lead').rstrip();Q=calls(o)
        if over and Q:break   # đã hết trần mà lượt xem lại còn muốn tra thêm -> kết luận từ sổ + đoạn đã xem
        if not Q:
            pred=tail(o) if c['force'] else answer(o)
            if pred!='No answer found':
                if c['look'] and looked is None:
                    J,x=view(pred);looked=dict(first=pred,shown=J,at=len(R))|({'chk':dict(chk)} if c['chk'] else {});kept=pred;extra=1;seq+=after(o,x+CHK.format('' if not J else 'read the source passages above in full, and ' if c['look']=='src' else 'read the source passages above, which you have not seen yet, and '),False);continue
                end='answered';break
            seq+=after(o,HINT,False);continue
        obs=[];stop=False
        for q in Q:
            S=ix(q);m=max(S) or 1;t=len(R);g=max([jac(tk(q),x) for x in sq],default=0);sq.append(tk(q));F={};new=set()
            I=[k for k in range(len(ix.K)) if not c['gate'] or u(max([S[j]/m for j in range(ix.N) if ix.fl[j][0]==k and j not in L] or [0]),t,g)>=W['theta']]
            for k in I:
                s=call(sub_prompt(ix.K[k],q),512,'read');d=None if (re.match(r'\W*unknown',s,re.I) if c['keep'] else re.search('[uU]nknown',s)) else parse_sub(s)
                if d:F[f'agent_{k}']=d;new|=ix.src(d,k)
            fresh=new-L;rec=dict(q=q,read=I,found=dict(F),new=sorted(fresh),opened=[])
            if not fresh:
                todo=[j for j in sorted(range(ix.N),key=lambda j:-S[j]) if S[j]>=.7*m and S[j]>0 and j not in op and (c['open']==1 or j in L|new)][:3] if c['open'] else []
                for j in todo:F[f'passage_{j}']={'evidence':ix.P[j]};op.add(j)
                rec['opened']=todo;L|=set(todo);shut=0 if todo else shut+1
            else:shut=0
            L|=new;R.append(rec|dict(found=F));obs.append(json.dumps(F,indent=2,ensure_ascii=False) if F else 'No agents found relevant information for this query.')
        seq+=after(o,'\n</tool_response>\n<tool_response>\n'.join(obs),True)
        if c['close'] and shut>=c['close']:end='closed';break
        if c['judge'] and dec(call(oneshot_p(q0,fnd(R),JUD),400,'stop'))=='STOP':end='judged';break
        if c['same']:
            a=norm(tail(call(oneshot_p(q0,fnd(R),ANS),400,'stop')))
            if a and a==prev:end='same';break
            prev=a
        if len(seq)>55000:end='context_full';break
    if end!='answered' and c['force']:pred=conclude();pred=looked['first'] if pred=='No answer found' and looked and looked['first'] else pred
    return dict(id=r['id'],arm=arm,pred=pred,status=end,rounds=R,ledger=sorted(L),opened=sorted(op),looked=looked,chk=chk or None,nch=len(ix.K),use=dict(U))|scores(pred,r['answers'])
def cached(cf,raw=raw):
    C={}
    if os.path.exists(cf):
        for l in open(cf):
            if l.endswith('\n'):k,v=json.loads(l);C[k]=v
    fo=open(cf,'a')
    def llm(p,mx):
        k=hashlib.sha256(f'{mx}|{p}'.encode()).hexdigest()
        if k not in C:r=raw(p,mx);C[k]=[r['response'],r['prompt_eval_count'],r['eval_count'],r['done_reason']];fo.write(json.dumps([k,C[k]])+'\n');fo.flush()
        return C[k]
    return llm
def main(arm,data,out,lo=0,hi=10**9,llm=None):
    llm=llm or cached(H+'/cache_loop.jsonl');done={json.loads(l)['id'] for l in open(out)} if os.path.exists(out) else set()
    with open(out,'a') as f:
        for r in json.load(open(data))[lo:hi]:
            if r['id'] in done:continue
            t=time.time();x=run(r,arm,llm);x['sec']=round(time.time()-t,1);f.write(json.dumps(x,ensure_ascii=False)+'\n');f.flush();print(arm,r['id'],x['status'],len(x['rounds']),x['strict'],x['sec'],flush=True)
if __name__=='__main__':main(*sys.argv[1:4],*map(int,sys.argv[4:6]))
