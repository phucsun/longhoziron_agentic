"""ST-1 · Phát lại điểm dừng toàn cục trên quỹ đạo E2 nhánh A. python3 replay.py {E|J|P} [LO HI]   -> st_{E,J,P}.jsonl, chạy lại thì làm tiếp.
Dừng toàn cục chỉ CẮT CỤT quỹ đạo, nên trạng thái trước lúc cắt đúng như thật (khác dừng cục bộ).
E: trả lời từ mọi finding tới vòng t (prompt y hệt nhánh F của E2; ở vòng cuối phải trùng F). J: hỏi đã đủ chưa. P: như E, nhưng mỗi đoạn đã có mảnh trích được mở nguyên đoạn nguồn.
Cache riêng, không đụng cache2.jsonl. Cấu hình sinh y như E2."""
import sys,os,json,re,hashlib,urllib.request,time
H=os.path.dirname(os.path.abspath(__file__));PP=os.path.join(H,'../parser_pilot');sys.path[:0]=[PP,os.path.join(H,'../arch_pilot')]
from run import norm,answer,strict,sub_em
CF=os.path.join(H,'cache_st.jsonl')
def oneshot_p(q,ev,tail):return '<|im_start|>user\n'+tail[0]+'\n\n# Evidence\n'+ev+'\n\n# Question\n'+q+'\n\n'+tail[1]+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
ANS=('Answer the question using the evidence below. The evidence may be incomplete or partly irrelevant; still give the single most likely answer.','Reason in at most three sentences, then write the final answer inside <answer>your answer</answer>.')
JUD=('Given a question and the evidence gathered so far, decide whether the evidence is sufficient to give a complete and accurate final answer.','In at most three sentences, state what information the question needs and which part is still missing. Then write exactly one line: "Decision: STOP" if every needed part is present, or "Decision: CONTINUE" if any needed part is missing.')
def fnd(R):
    s=[]
    for x in R:
        for a,d in x['found'].items():
            l=f"- ({a}) query: {x['q']} | quote: {d.get('evidence') or d.get('raw_response')} | answer: {d.get('answer')}"
            if l not in s:s.append(l)
    return '\n'.join(s) or '(none)'
def opened(R,o,t,P):   # các đoạn nguồn đã có mảnh trích mà lead nhận, theo thứ tự thấy; rồi tới finding thô
    seen=[]
    for r in o['R'][:t]:
        for j in r['led']:
            if j not in seen:seen.append(j)
    return ''.join(f'[Source passage] {P[j]}\n\n' for j in seen)+fnd(R[:t])
def scores(p,G):return dict(sub_em=int(sub_em(p,G)),strict=int(strict(p,[G[0]]+[g for g in G[1:] if len(norm(g))>1])))
def dec(t):
    m=re.findall(r'Decision:\W*(STOP|CONTINUE)',t,re.I);return m[-1].upper() if m else None
def raw(p,mx):
    b=json.dumps(dict(model='qwen3.5:4b',prompt=p,raw=True,stream=False,keep_alive='30m',options=dict(temperature=0,seed=0,num_predict=mx,num_ctx=16384,stop=['<|im_end|>']))).encode()
    return json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/generate',b),timeout=300))
def main(arm,lo=0,hi=10**9,raw=raw,out=None,cf=CF):
    import e2_prompt_check as K;K.check(sys.modules[__name__])
    out=out or os.path.join(H,f'st_{arm}.jsonl');C={}
    if os.path.exists(cf):
        for l in open(cf):k,v=json.loads(l);C[k]=v
    done={(x['id'],x['t']) for x in map(json.loads,open(out))} if os.path.exists(out) else set()
    O=json.load(open(os.path.join(H,'rounds.json')));E={(e:=json.loads(l))['id']:e for l in open(PP+'/e2.jsonl')}
    if arm=='P':
        import p8_closed as P8;CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'{PP}/data/{s}_100.json'))}
    with open(out,'a') as fo,open(cf,'a') as fc:
        for o in O[lo:hi]:
            e=E[o['id']];R=e['A']['rounds'];P=[re.sub(r'^Paragraph \d+: ','',b).strip() for _,b in P8.IX(CT[o['id']]).fl] if arm=='P' else None;t0=time.time()
            for t in range(1,len(R)+1):
                if (o['id'],t) in done:continue
                ev=opened(R,o,t,P) if arm=='P' else fnd(R[:t]);p=oneshot_p(e['q'],ev,JUD if arm=='J' else ANS);k=hashlib.sha256(p.encode()).hexdigest()
                if k not in C:r=raw(p,400);C[k]=[r['response'],r['prompt_eval_count'],r['eval_count'],r['done_reason']];fc.write(json.dumps([k,C[k]])+'\n');fc.flush()
                y=C[k];x=dict(id=o['id'],t=t,T=len(R),out=y[0],pin=y[1],pout=y[2],why=y[3]);x|=dict(dec=dec(y[0])) if arm=='J' else dict(pred=answer(y[0]))|scores(answer(y[0]),e['gold'])
                fo.write(json.dumps(x,ensure_ascii=False)+'\n');fo.flush()
            print(arm,o['id'],len(R),'vòng',round(time.time()-t0),'s',flush=True)
if __name__=='__main__':main(sys.argv[1],*map(int,sys.argv[2:4]))
