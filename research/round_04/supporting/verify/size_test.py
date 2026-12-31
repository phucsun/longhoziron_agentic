"""Do model quá yếu? Cùng 40 lượt nhận đáp án thật của E2, cùng lời nhắc, đổi model. gemma3 4B và 12B cùng họ nên chênh giữa hai bản gần với tác động của cỡ.
S: hỏi khi đã thấy mảnh (bản 2) · P: kế hoạch từ câu hỏi rồi điền (3b). Mốc: nhãn mù của Codex. 40 câu chọn lọc: chỉ là sàng lọc.
Đọc: 12B phân biệt đúng/sai rõ hơn 4B -> năng lực là phần quan trọng; hai bản ngang nhau -> cách hỏi/kiến trúc đáng ngờ hơn."""
import sys,json,re,urllib.request;import gate_real as G;from plan2 import *
sys.path.insert(0,'../close')
def mk(model):
    def raw(p,mx):
        m=re.search(r'<\|im_start\|>user\n(.*?)<\|im_end\|>',p,re.S)[1];b=json.dumps(({'think':False} if model.startswith('qwen') else {})|dict(model=model,messages=[dict(role='user',content=m)],stream=False,options=dict(temperature=0,seed=0,num_predict=mx,num_ctx=8192))).encode()
        z=json.load(urllib.request.urlopen(urllib.request.Request('http://localhost:11434/api/chat',b),timeout=600));return dict(response=z['message']['content'],prompt_eval_count=z.get('prompt_eval_count'),eval_count=z.get('eval_count'),done_reason=z.get('done_reason'))
    return L.cached(f"cache_size_{model.replace(':','_')}.jsonl",raw)
if __name__=='__main__':
    from common_log import traj,IX
    T=traj('e2.jsonl');K=json.load(open('blind40_key.json'));C={K[int(m[1])-1]:m[2]!='V' for l in open('../codex_raw/L54_answer.md') if (m:=re.match(r'\s*(\d+)\|(.)\|',l))};al={}
    for model in sys.argv[1:]:
        llm=mk(model);o=[]
        for i in K:
            t=T[i];F=V.frags(t['R']);z=V.parse(llm(oneshot_p(t['q'],V.prompt(t['q'],F,None),V.VERQ),600)[0]);S=V.states(z,F,IX[i]) if z else [];_,Pt,b=G.check(t['q'],F,IX[i],llm);o.append(dict(id=i,ok=bool(t['ok']),S=not S or any(s['state']!='VERIFIED' for s in S),P=b,codex=C[i],st=S,plan=Pt))
        json.dump(o,open(f"size_{model.replace(':','_')}.json",'w'),ensure_ascii=False,indent=1)
        for m in('S','P','codex'):print(model,m,'báo ở câu sai',sum(x[m] for x in o if not x['ok']),'/16 · câu đúng',sum(x[m] for x in o if x['ok']),'/24 · trùng Codex',sum(x[m]==x['codex'] for x in o),'/40',flush=True)
