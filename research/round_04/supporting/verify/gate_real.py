"""Bộ phát hiện thiếu (kế hoạch từ câu hỏi -> điền) trên QUỸ ĐẠO THẬT. Không mở tập xác nhận.
E2  : 40 lượt nhận đáp án đã gán nhãn mù (16 sai chọn lọc, 24 đúng) — so với Codex.
Q   : lời nhắc bản 2 (thấy mảnh) ở trạng thái ĐỦ của 100 câu diag, để so báo nhầm công bằng với plan2.
DEV : mảnh của T5 trên diag, sau DEV-2 -> chính sách ghép: báo thiếu thì lấy đáp án T5-last, không thì giữ T5. Không chạy thêm vòng kín."""
import sys,json;import plan2 as Z;from plan2 import *
def check(q,F,ix,llm):P=plan(q,llm);S=resolve(P,fill(P,F,llm),F,ix) if P else [];return P,S,not S or any(s['state']!='VERIFIED' for s in S)
def main(M):
    llm=L.cached('cache_gate.jsonl' if M!='Q' else 'cache_gapQ_full.jsonl');o=[]
    if M=='E2':
        sys.path.insert(0,'../close');from common_log import traj,IX
        T=traj('e2.jsonl');K=json.load(open('blind40_key.json'));C={K[int(m[1])-1]:m[2]!='V' for l in open('../codex_raw/L54_answer.md') if (m:=re.match(r'\s*(\d+)\|(.)\|',l))}
        for i in json.load(open('blind40_key.json')):
            t=T[i];P,S,b=check(t['q'],V.frags(t['R']),IX[i],llm);o.append(dict(id=i,ok=bool(t['ok']),flag=b,plan=P,st=S));print(i,t['ok'],b,[(s['need'][:60],s['value'][:20],s['state'][:5]) for s in S],flush=True)
        for k in(False,True):print('đúng' if k else 'sai','báo thiếu',sum(x['flag'] for x in o if x['ok']==k),'/',sum(x['ok']==k for x in o),'| luật dưới 3 mảnh',sum(len(V.frags(T[x['id']]['R']))<3 for x in o if x['ok']==k))
        print('trùng nhãn thiếu của Codex',sum(x['flag']==C[x['id']] for x in o),'/40; luật dưới 3 mảnh',sum((len(V.frags(T[x['id']]['R']))<3)==C[x['id']] for x in o),'/40')
    if M=='Q':
        for r in json.load(open('../parser_pilot/data/musique16k_diag.json')):
            ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];F=[(ix.fl[num.index(int(h['doc']))][0],{'evidence':h['text'],'answer':h['a']},h['text']) for h in r['hops']];z=V.parse(llm(oneshot_p(r['input'],V.prompt(r['input'],F,None),V.VERQ),600)[0]);S=V.states(z,F,ix) if z else [];o.append(dict(id=r['id'],flag=not S or any(s['state']!='VERIFIED' for s in S)))
        print('bản 2, trạng thái ĐỦ: báo nhầm',sum(x['flag'] for x in o),'/',len(o))
    if M=='DEV':
        rd=lambda f:{(x:=json.loads(l))['id']:x for l in open(f)};A,B=rd('../close/dev1_T5.jsonl'),rd('dev2_T5-last.jsonl')
        for r in json.load(open('../parser_pilot/data/musique16k_diag.json')):
            i=r['id'];P,S,b=check(r['input'],V.frags(A[i]['rounds']),L.IX(r['context']),llm);g=B[i]['looked'] or {};same=[(z['q'],z['found']) for z in B[i]['rounds'][:g.get('at',99)]]==[(z['q'],z['found']) for z in A[i]['rounds']] and g.get('first') in(None,A[i]['pred']);cnt=len(V.frags(A[i]['rounds']))<3;o.append(dict(id=i,same=same,cnt=B[i]['strict'] if cnt else A[i]['strict'],ok=A[i]['strict'],flag=b,look=B[i]['strict'],gate=B[i]['strict'] if b else A[i]['strict'],plan=P,st=S))
        n=len(o);print('T5',sum(x['ok'] for x in o),'luôn xem',sum(x['look'] for x in o),'chỉ xem khi báo thiếu',sum(x['gate'] for x in o),'đối chứng: chỉ xem khi dưới 3 mảnh',sum(x['cnt'] for x in o),'| câu ghép được hợp lệ',sum(x['same'] for x in o),'/',n,'| báo: câu sai',sum(x['flag'] for x in o if not x['ok']),'câu đúng',sum(x['flag'] for x in o if x['ok']))
        w=[x for x in o if x['same']];print('CHỈ câu ghép hợp lệ:',len(w),{k:sum(x[k] for x in w) for k in('ok','look','gate','cnt')})
        for k in('look','gate','cnt'):print(k,'(chỉ câu ghép hợp lệ) S→Đ',sum(x[k]>x['ok'] for x in w),'Đ→S',sum(x[k]<x['ok'] for x in w))
    json.dump(o,open(f'gate_{M}.json','w'),ensure_ascii=False,indent=1)
if __name__=='__main__':main(sys.argv[1])
