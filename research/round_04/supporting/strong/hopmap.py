"""Bản đồ lỗi theo chặng trên MuSiQue diag (có đáp án vàng từng chặng). Chặng hỏng ĐẦU TIÊN của mỗi câu quyết định nhãn:
 chưa tìm      đoạn vàng của chặng không nằm trong 5 đoạn BM25 đầu của bất kỳ truy vấn nào và reader không trích
 reader bỏ sót đoạn vàng lọt nhóm đầu nhưng không mảnh nào mang giá trị vàng của chặng
 chốt sai      không có giá trị vàng, và truy vấn sau dùng một giá trị KHÁC đã nhận cho chặng này (cầu nối sai lan xuống)
 ghép sai      mọi chặng đều có giá trị vàng trong mảnh nhưng đáp án cuối sai
Khớp chuỗi đã chuẩn hoá: cận dưới của 'có giá trị'. In danh sách để đọc tay. python3 hopmap.py FILE.jsonl"""
import sys,json,re;sys.path[:0]=['../actions','../verify'];import loop as L
from run import norm
from collections import Counter
def label(e,r,ix):
    if e['strict']:return 'đúng',None
    num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];H=r['hops'];F=[(n,norm(str(d.get('answer') or '')),norm(str(d.get('evidence') or ''))) for n,x in enumerate(e['rounds']) for d in x['found'].values()];has=lambda a,s:f' {a} ' in f' {s} '
    for k,h in enumerate(H[:-1] if False else H):
        a=norm(h['a']);j=num.index(int(h['doc']))
        if any(has(a,x) or has(a,y) for _,x,y in F):continue
        top=False
        for x in e['rounds']:
            s=ix(x['q']);top|=j in sorted(range(ix.N),key=lambda t:-s[t])[:5]
        qs=' '.join(norm(x['q']) for x in e['rounds'][1:]);wr=[v for _,v,_ in F if v and v not in('unknown','none','null') and len(v.split())<=8 and has(v,qs) and not has(v,norm(r['input']))]
        return ('chốt sai' if wr and k<len(H)-1 else 'reader bỏ sót' if top else 'chưa tìm'),k+1
    return 'ghép sai',len(H)
if __name__=='__main__':
    D={r['id']:r for r in json.load(open('../parser_pilot/data/musique16k_diag.json'))};X={(x:=json.loads(l))['id']:x for l in open(sys.argv[1])};C=Counter();K=Counter()
    for i,e in X.items():
        l,k=label(e,D[i],L.IX(D[i]['context']));h=len(D[i]['hops']);C[l]+=1;K[h,l]+=1
        if l!='đúng':print(l,'| chặng',k,'/',h,'|',D[i]['input'][:110],'| vàng',D[i]['answers'][:1],'| trả lời',str(e['pred'])[:80],'| chặng vàng',[z['a'][:25] for z in D[i]['hops']],'| tìm được',[str(d.get('answer'))[:25] for x in e['rounds'] for d in x['found'].values()][:8])
    print(len(X),dict(C));[print(k,v) for k,v in sorted(K.items())]
