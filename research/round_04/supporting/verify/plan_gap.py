"""Bản sửa 3: danh sách mắt xích lập TỪ CÂU HỎI, trước khi thấy mảnh; rồi model điền từng mục đã khoá. Cùng 100 trạng thái với name_gap.
P: model tự tách · G: câu hỏi con vàng (tách lỗi 'tách' khỏi lỗi 'điền'; chỉ chẩn đoán)"""
import name_gap as N;from name_gap import *
PLAN=('Split the question into the shortest chain of simple look-ups. Each step asks for exactly one fact about one entity. Do not answer anything.','Write only a JSON list of 2 to 4 strings, in the order they must be looked up. Refer to the answer of step 1 as #1, of step 2 as #2, and so on. The last step must give the answer to the question.')
FILL=('For each numbered step, find the evidence quote that directly states its answer. A quote about a different entity or a different relation does not count. Do not use outside knowledge.','Write only a JSON list with exactly one item per step: [{"step": 1, "value": "shortest answer stated by the quote, or null", "fragment": number of the quote or null}].')
def one(q,p):return '<|im_start|>user\n'+p[0]+'\n\n# Question\n'+q+'\n\n'+p[1]+'<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n'
def plan(q,llm):
    y=llm(one(q,PLAN),300)[0];m=re.search(r'\[.*\]',y,re.S)
    try:z=[str(x if isinstance(x,str) else list(x.values())[-1]) for x in json.loads(m[0])]
    except Exception:z=[re.sub(r'^\W*\d+\W+','',l).strip(' ",') for l in y.split('\n') if '?' in l]
    return z[:4] or None
def fill(Pn,F,llm):
    ev='\n'.join(f'{i}. quote: {e} | answer: {d.get("answer")}' for i,(_,d,e) in enumerate(F,1));y=llm(oneshot_p('\n'.join(f'{i}. {x}' for i,x in enumerate(Pn,1)),ev,FILL).replace('# Question','# Steps'),400)[0];Z={}
    for s in re.findall(r'\{[^{}]*\}',y):
        try:x=json.loads(s);Z[int(x['step'])]=x
        except Exception:pass
    return Z
def resolve(Pn,Z,F,ix):   # thay #k bằng giá trị đã vững; mắt xích có chỗ trống chưa giải thì chưa tra được
    val={};o=[]
    for i,p in enumerate(Pn,1):
        need=re.sub(r'#(\d+)',lambda m:val.get(int(m[1]),m[0]),p);x=Z.get(i,{});s=V.states([dict(need=need,value=x.get('value'),fragment=x.get('fragment'))],F,ix)[0]
        if s['state']=='VERIFIED':val[i]=s['value']
        s['open']='#' in need;o.append(s)
    return o
def main(M):
    D=json.load(open('../parser_pilot/data/musique16k_diag.json'));llm=L.cached(f'cache_plan{M}.jsonl');o=[]
    for r in D:
        ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];H=r['hops'];k=random.Random('0'+r['id']).randint(1,len(H)-1);S=[num.index(int(h['doc'])) for h in H[:k]];j=num.index(int(H[k]['doc']))
        if j in S:continue
        F=[(ix.fl[i][0],{'evidence':h['text'],'answer':h['a']},h['text']) for h,i in zip(H,S)];A=[h['a'] for h in H[:k]];rs=lambda t:re.sub(r'#(\d+)',lambda m:A[int(m[1])-1] if int(m[1])<=k else m[0],t);sub=rs(H[k]['q']);sn=set(S)
        Pn=[h['q'] for h in H] if M=='G' else plan(r['input'],llm);st=resolve(Pn,fill(Pn,F,llm),F,ix) if Pn else [];g=bm(ix,r['input']+' '+' '.join(A),sn);w=[x for x in st if x['state']!='VERIFIED' and not x['open']] or [x for x in st if x['state']!='VERIFIED'];w=w[:1]
        tg,nt=V.target(w,ix,sn,g);gp=bm(ix,w[0]['need'],sn) if w else g
        o.append(dict(id=r['id'],k=k,plan=Pn,st=st,sub=sub,weak=bool(w),nver=sum(x['state']=='VERIFIED' for x in st),hit=dict(ans=j in g,gap=j in gp,tgt=j in tg,oracle=j in bm(ix,sub,sn))));print(r['id'],k,'|',sub[:60],'|| kế hoạch',[p[:60] for p in Pn or []],'|| thiếu:',w[0]['need'][:80] if w else None,o[-1]['hit'],flush=True)
    json.dump(o,open(f'plan_gap{M}.json','w'),ensure_ascii=False,indent=1);n=len(o);print(M,n,'| nêu được mắt xích chưa vững',sum(x['weak'] for x in o),'| số mắt xích vững đúng bằng k',sum(x['nver']==x['k'] for x in o),'nhiều hơn k (nhận khống)',sum(x['nver']>x['k'] for x in o),'|',{h:f"{100*sum(x['hit'][h] for x in o)/n:.0f}%" for h in o[0]['hit']})
if __name__=='__main__':main(sys.argv[1])
