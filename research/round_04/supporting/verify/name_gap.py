"""Model 4B có nêu đúng mắt xích thiếu không? MuSiQue diag (phát triển), 1 trạng thái/câu: đã có các chặng trước k (k chọn ngẫu nhiên, seed 0), thiếu chặng k.
Mảnh = câu bằng chứng của chặng + đáp án chặng (mô phỏng reader trích đúng; thuận lợi hơn thực tế). So đoạn vàng chặng k có vào 5 đoạn không:
 ans (chung) · q0+gap (cách ghép của S2G-RAG: câu hỏi gốc + mục thiếu; chỉ mô phỏng bước ghép) · gap (chỉ mục thiếu) · tgt (links.target thật) · oracle (câu hỏi con vàng)
MODE: Q = giấu đáp án dự kiến; J = cho xem đáp án dự kiến SAI (đáp án của chặng gần nhất, kiểu lỗi nhận sớm)"""
import sys,json,re,random;sys.path[:0]=['../actions'];import loop as L,links as V
from replay import oneshot_p
def bm(ix,q,S,n=5):s=ix(q);return [j for j in sorted(range(ix.N),key=lambda j:-s[j]) if j not in S][:n]
def main(M,lo=0,hi=100):
    D=json.load(open('../parser_pilot/data/musique16k_diag.json'))[lo:hi];llm=L.cached(f'cache_gap{M}.jsonl');o=[]
    for r in D:
        ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];H=r['hops'];k=random.Random('0'+r['id']).randint(1,len(H)-1);S=[num.index(int(h['doc'])) for h in H[:k]];j=num.index(int(H[k]['doc']))
        if j in S:continue
        F=[(ix.fl[i][0],{'evidence':h['text'],'answer':h['a']},h['text']) for h,i in zip(H,S)];A=[h['a'] for h in H[:k]];sub=re.sub(r'#(\d+)',lambda m:A[int(m[1])-1] if int(m[1])<=k else '',H[k]['q'])
        y=llm(oneshot_p(r['input'],V.prompt(r['input'],F,None if M=='Q' else A[-1]),V.VERQ if M=='Q' else V.VER),600);Z=V.parse(y[0]);st=V.states(Z,F,ix) if Z else None;sn=set(S)
        g=bm(ix,r['input']+' '+' '.join(A),sn);w=[x['need'] for x in st or [] if x['state']!='VERIFIED'];tg,nt=V.target(st,ix,sn,g)
        o.append(dict(id=r['id'],k=k,n=len(H),st=st,weak=w,sub=sub,hit=dict(ans=j in g,q0gap=j in bm(ix,r['input']+' '+' '.join(w[:1]),sn) if w else j in g,gap=j in bm(ix,w[0],sn) if w else j in g,tgt=j in tg,oracle=j in bm(ix,sub,sn))));print(r['id'],k,'|',sub[:70],'|| nêu:',[x[:70] for x in w],o[-1]['hit'],flush=True)
    json.dump(o,open(f'name_gap{M}.json','w'),ensure_ascii=False,indent=1);n=len(o);print(M,n,'câu | có nêu ≥1 mắt xích chưa vững',sum(bool(x['weak']) for x in o),'| không đọc được',sum(x['st'] is None for x in o),'|',{h:f"{100*sum(x['hit'][h] for x in o)/n:.0f}%" for h in o[0]['hit']})
if __name__=='__main__':main(sys.argv[1],*map(int,sys.argv[2:]))
