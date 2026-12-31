"""Khi phép nối đứt ở chặng j, phần bên phải (j+1..k, biến để ngỏ) có thu hẹp được biến thiếu không? Từ cache UR-1, không gọi model.
Với mỗi câu dạng CHUỖI: tìm chặng đứt trong bảng U (sau khi vá bằng câu trả lời B thật, không dùng đáp án vàng của chặng đứt). Tính tập giá trị x_j khả dĩ từ bên phải = chủ thể của các chuỗi nối đủ j+1..k.
Báo: |tập|, có chứa giá trị vàng không, số đáp án cuối khác nhau, đúng khi duy nhất."""
import sys,json,re,hashlib;sys.path[:0]=['../actions','../verify'];import loop as L,ur1 as U,joinlib as J
from run import norm
def tables(BK):
    C={(z:=json.loads(l))['key']:z for l in open(f"ur1_{BK.replace(':','_')}.jsonl")};bt={}
    for z in C.values():
        q=z['prompt'].split('Relations to look for')[0];bt.setdefault(q[:3000]+str(len(q)),[]).append(z)
    Z={z['id']:z for z in json.load(open(f"ur1_{BK.replace(':','_')}.json"))};D={r['id']:r for r in U.D};o=[]
    for i,z in Z.items():
        r=D[i];ix=L.IX(r['context']);H=r['hops'];T=[]
        for c in C.values():
            p=c['prompt']
            if 'Relations to look for' in p and p[6:400] in ''.join(['\n\n'.join(ix.P)]) and all(f"{n}. " in p for n in range(1,len(H)+1)) and re.sub(r'#\d+','[any]',H[0]['q'].split('>>')[-1].strip()) in p:T+=[t for t in J.parse(c['text'],len(H))]
        o.append((i,H,T,z['hops']))
    return o
def main(BK):
    n=dut=0;S=[]
    for i,H,T,hp in tables(BK):
        ref=[[int(x) for x in re.findall(r'#(\d+)',h['q'])] for h in H]
        if any(r!=[j] for j,r in enumerate(ref[1:],1)) or ref[0]:continue   # chỉ chuỗi thẳng
        n+=1;k=len(H);edge=[h['u'] or h['b'] for h in hp]
        for j in range(k-1):
            if edge[j]:continue
            dut+=1;chain=[t for t in T if t[0]==j+2];end=[(t[1],t) for t in chain]
            for m in range(j+3,k+1):end=[(s,u) for s,t in end for u in T if u[0]==m and U.same(u[1],t[2])]
            X=sorted({norm(s) for s,_ in end});A=sorted({norm(t[2]) for _,t in end});g=H[j]['a'];S.append(dict(id=i,j=j+1,k=k,x=len(X),has=any(U.same(x,g) for x in X),ans=len(A),ok=any(U.same(a,H[-1]['a']) for a in A)));print(BK,i[:26],'đứt chặng',j+1,'/',k,H[j]['q'][:45],'| vàng',g,'| ứng viên từ phải',X[:7],'| đáp án',A[:5])
    print(BK,'câu chuỗi thẳng',n,'| chỗ đứt (không phải chặng cuối)',dut,'| tập phải chứa giá trị vàng',sum(s['has'] for s in S),'| đáp án duy nhất',sum(s['ans']==1 for s in S),'đúng',sum(s['ans']==1 and s['ok'] for s in S))
if __name__=='__main__':main(sys.argv[1])
