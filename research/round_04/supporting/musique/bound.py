# Cùng đoạn hỗ trợ, cùng model: câu hỏi con chưa điền [X] (ext2) so với đã điền tên đúng. Câu lấy từ rest.json (ngoài test, dev).
import json,re,time,sys
from concurrent.futures import ThreadPoolExecutor
from ext2 import chat,ext2,sim
from ext import show
D=json.load(open('rest.json'))[int(sys.argv[1]):int(sys.argv[2])];t=time.time();J=[(r,k) for r in D for k in range(1,len(r['steps']))]
def q(r,k,fill):
    s=re.sub(r'#\d',lambda m:r['gold'][int(m[0][1:])-1] if fill else '[X]',r['steps'][k]);return show([s])[3:]
def one(j):
    r,k=j;p=r['P'][r['sup'][k]];g=r['gold'][k]
    un=any(e[0]==k+1 and sim(e[2],g) for e in ext2('gemma3:4b',r,p))                       # chỉ cần đáp án đúng, bỏ qua tên đầu
    A=lambda f:chat('gemma3:4b',f"Paragraph: {p}\n\nQuestion{'' if f else ' ([X] is an unknown name)'}: {q(r,k,f)}\nAnswer in at most 6 words, copied from the paragraph. If the paragraph does not answer it, write NONE.",25)
    return un,sim(A(0),g),sim(A(1),g)
with ThreadPoolExecutor(2) as ex: R=list(ex.map(one,J))
print('bước 2 trở đi, n=%d: hỏi gộp chưa điền %.2f | hỏi riêng chưa điền %.2f | hỏi riêng đã điền %.2f | %.0f giây'%(len(R),*(sum(x)/len(R) for x in zip(*R)),time.time()-t),R)
