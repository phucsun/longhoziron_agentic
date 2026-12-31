"""Bản sửa 4: lập kế hoạch từ câu hỏi, có ví dụ mẫu tự viết (không lấy từ dữ liệu), rồi điền. Đo ở hai trạng thái mỗi câu: THIẾU chặng k (như name_gap) và ĐỦ mọi chặng.
Phát hiện = có mắt xích không VERIFIED. P: kế hoạch của model · G: kế hoạch vàng (chẩn đoán)"""
import plan_gap as Q;from plan_gap import *
Q.PLAN=(PLAN[0],PLAN[1]+'\n\nExample question: In what year was the university attended by the author of The Glass Harbor founded?\nExample output: ["Who is the author of The Glass Harbor?", "Which university did #1 attend?", "In what year was #2 founded?"]')
def main(M):
    D=json.load(open('../parser_pilot/data/musique16k_diag.json'));llm=L.cached(f'cache_plan2{M}.jsonl');o=[]
    for r in D:
        ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];H=r['hops'];k=random.Random('0'+r['id']).randint(1,len(H)-1);J=[num.index(int(h['doc'])) for h in H]
        if J[k] in J[:k]:continue
        Pn=[h['q'] for h in H] if M=='G' else plan(r['input'],llm);x=dict(id=r['id'],k=k,n=len(H),plan=Pn)
        for nm,m in(('thiếu',k),('đủ',len(H))):
            F=[(ix.fl[i][0],{'evidence':h['text'],'answer':h['a']},h['text']) for h,i in zip(H[:m],J)];st=resolve(Pn,fill(Pn,F,llm),F,ix) if Pn else [];x[nm]=st;x['báo '+nm]=not st or any(s['state']!='VERIFIED' for s in st)
        o.append(x);print(r['id'],k,Pn,[s['state'][:4] for s in x['thiếu']],[s['state'][:4] for s in x['đủ']],flush=True)
    json.dump(o,open(f'plan2{M}.json','w'),ensure_ascii=False,indent=1);n=len(o);print(M,n,'| kế hoạch rỗng',sum(not x['plan'] for x in o),'đúng số bước',sum(len(x['plan'] or [])==x['n'] for x in o),'| báo thiếu khi THIẾU',sum(x['báo thiếu'] for x in o),'| báo thiếu khi ĐỦ (nhầm)',sum(x['báo đủ'] for x in o))
if __name__=='__main__':main(sys.argv[1])
