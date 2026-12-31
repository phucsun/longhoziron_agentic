"""Đại lượng trung gian trên trace E2 (chỉ đọc). Cần nhãn vàng: các mục đánh dấu [V]. Không [V]: hệ thống thật cũng quan sát được."""
import json,re,sys
from run import norm,parse_sub
E=[json.loads(l) for l in open(sys.argv[1] if len(sys.argv)>1 else 'e2.jsonl')]
def ov(q,g):
    x=norm(q).split();y=set(norm(g).split());return bool(x) and sum(w in y for w in x)/len(x)>=.9
def same(a,b): a,b=set(norm(a).split()),set(norm(b).split());return bool(a&b) and len(a&b)/min(len(a),len(b))>=.5
for s in('hqa','2wiki'):
    X=[e for e in E if e['set']==s];c=dict.fromkeys('calls unk quote gold goldcut goldrep kept noise rounds empty conf multi dup'.split(),0);suf=[];ex=[];one=0
    for e in X:
        seen=set();S=None;R=e['A']['rounds'];qs=set();gc=e['gp']
        for k,r in enumerate(R):
            c['rounds']+=1;c['dup']+=norm(r['q']) in qs;qs.add(norm(r['q']));c['empty']+=not r['found']
            an=[str(d.get('answer','')) for d in r['found'].values()];g=[]
            for a in an:
                if not any(same(a,b) for b in g): g.append(a)
            c['conf']+=len(g)>1;c['multi']+=len(an)>1
            for i,t in enumerate(r['raw']):
                c['calls']+=1
                if re.match(r'\W*unknown',t,re.I): c['unk']+=1;continue
                d=parse_sub(t) or {};G={j for j,p in enumerate(gc) if ov(str(d.get('evidence','')),p)};K=f'agent_{i}' in r['found']
                c['quote']+=1;c['gold']+=bool(G);c['goldcut']+=bool(G) and not K;c['kept']+=K;c['noise']+=K and not G;c['goldrep']+=bool(G) and K and G<=seen
                if K:seen|=G
            if S is None and len(seen)==len(gc): S=k+1
        if S: suf.append(S);ex.append(len(R)-S)
    n=len(X);P=lambda a,b:f'{a}/{b} ({100*a/max(1,b):.0f}%)'
    print(f"== {s} n={n}, lượt/câu {c['rounds']/n:.1f}\n agent im lặng {P(c['unk'],c['calls'])} | lượt không ai trả lời {P(c['empty'],c['rounds'])} | hỏi lặp nguyên văn {P(c['dup'],c['rounds'])}\n lượt có >=2 đáp án khác nhau {P(c['conf'],c['rounds'])}\n [V] trích đúng đoạn vàng nhưng bị loại {P(c['goldcut'],c['gold'])} | trích vàng lặp lại {P(c['goldrep'],c['gold'])} | finding giữ lại nhưng không thuộc đoạn vàng {P(c['noise'],c['kept'])}\n [V] câu gom đủ mọi đoạn vàng {P(len(suf),n)}; lượt đầu tiên đủ TB {sum(suf)/max(1,len(suf)):.1f}; lượt thừa sau khi đủ TB {sum(ex)/max(1,len(ex)):.1f}")
