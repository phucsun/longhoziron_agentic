"""P2 · Giả định sống còn của phương án giữ nhiều ứng viên: một agent đọc trả lời được b ứng viên trong MỘT truy vấn không?
Dữ liệu: MuSiQue dev/diag 16K (không phải tập test), bước 2 trở đi, chunk chứa đoạn vàng. b=1,2,4,8; ứng viên giả là tiêu đề đoạn khác TRONG CÙNG chunk (khó hơn thực tế).
Đo: đúng đáp án của ứng viên thật; số ứng viên giả bị gán giá trị."""
from common import *
import random
os.chdir(os.path.dirname(os.path.abspath(__file__)))
N=int(sys.argv[1]) if len(sys.argv)>1 else 40;I=[]
for r in json.load(open(P+'/data/musique16k_diag.json')):
    K=chunks(r['context'],lambda s:len(s)/3.75,4096)
    for h in range(1,len(r['hops'])):
        x=r['hops'][h];prev=r['hops'][h-1]['a'];q=x['q']
        if f'#{h}' not in q or norm(prev) not in norm(x['text']) or norm(x['a']) not in norm(x['text']): continue
        c=next(c for c in K if re.search(rf'(?:^|\n)Paragraph {x["doc"]}: ',c));T=[t for t in re.findall(r'(?:^|\n)Paragraph \d+: (.*)',c) if norm(t)!=norm(prev) and norm(t) not in norm(x['text'])]
        I.append((c,q.replace(f'#{h}','[X]').replace('>>','—'),prev,x['a'],T));break
random.Random(1).shuffle(I);I=I[:N];print('mục',len(I))
T="""Read the document chunk, then fill in one line per candidate X.

**Document Chunk:**
{}

**Relation:** {}
**Candidates for [X]:**
{}

For every candidate output exactly one line: `number | value | short quote`. Use only what the chunk states about THAT candidate. If the chunk does not state it, write `number | NONE |`."""
R={}
for b in(1,2,4,8):
    ok=fp=nf=miss=0;H=[]
    for n,(c,q,x,a,D) in enumerate(I):
        g=random.Random(n);D=list(dict.fromkeys(D));L=g.sample(D,min(b-1,len(D)))+[x];g.shuffle(L);o=chat(T.format(c,q,'\n'.join(f'{i+1}. {l}' for i,l in enumerate(L))),60*b+60)
        V={int(m[1]):m[2].strip() for m in re.finditer(r'^\W*(\d+)\s*\|\s*([^|\n]*)',o,re.M)};v=V.get(L.index(x)+1,'NONE');h=norm(a) in norm(v) or (norm(v) and norm(v) in norm(a) and norm(v)!='none');H.append(int(bool(h)))
        miss+=sum(i+1 not in V for i in range(len(L)))
        for i,l in enumerate(L):
            if l!=x: nf+=1;fp+=norm(V.get(i+1,'NONE')) not in('none','')
    R[b]=H;print(f'b={b}: đúng {sum(H)}/{len(H)} | ứng viên giả bị gán giá trị {fp}/{nf} | thiếu dòng {miss}/{b*len(I)}',flush=True)
for b in(2,4,8): print(f'b={b} − b=1',boot([y-x for x,y in zip(R[1],R[b])]))
