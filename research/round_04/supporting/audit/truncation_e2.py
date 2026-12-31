"""CPU: phát lại E2 từ cache, ghép TỪNG prompt với prompt_eval_count của chính nó. Bị cắt thì ký tự/token của prompt dài sẽ vọt lên."""
import json,os,sys
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/../parser_pilot');sys.path.insert(0,'.');import e2
R=[];o=e2.gen
def g(p,mx,warm=None):
    import hashlib
    k=hashlib.sha256(f'{mx}|{p}'.encode()).hexdigest()
    if k not in e2.C: raise SystemExit('thiếu cache => dừng, không gọi model')
    R.append((mx,len(p),e2.C[k][1],e2.C[k][3]));return e2.C[k]
e2.gen=g;D={r['id']:r for r in e2.load()};n=0
for l in open('e2.jsonl'):
    if l.endswith('\n'): e2.parser(D[json.loads(l)['id']]);n+=1
for ten,mx in(('lead',2048),('reader',512)):
    X=[x for x in R if x[0]==mx];q=lambda S:(round(min(a[1]/a[2] for a in S),2),round(sum(a[1] for a in S)/sum(a[2] for a in S),2),round(max(a[1]/a[2] for a in S),2)) if S else None
    print(n,'câu',ten,len(X),'lượt | token prompt dài nhất',max(x[2] for x in X),'| ký tự/token (min, tb, max): ≤8192',q([x for x in X if x[2]<=8192]),'| >8192',len([x for x in X if x[2]>8192]),q([x for x in X if x[2]>8192]),'| dừng vì hết độ dài',sum(x[3]=='length' for x in X))
