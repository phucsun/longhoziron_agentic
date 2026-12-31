import json,sys
sys.path.insert(0,'../musique')
from ext2 import chat,sim,nz
from main import em
from ext import show
D=json.load(open('../musique/rest.json'))[40:48];M=json.load(open('m4.json'));A=json.load(open('ans_claude.json'));G=json.load(open(sys.argv[1])) if len(sys.argv)>1 else None
def read(r,m): 
    o=chat('gemma3:4b',f"Sub-questions, answered in order; [X] is the answer to the previous one:\n{show(r['steps'])}\n\nNotes:\n{m}\n\nFollow the sub-questions using only the notes. Then write the final line \"Answer: <short answer to the last sub-question>\".",130);return o.split('Answer:')[-1].strip(' .\n*')
for i,r in enumerate(D):
    p=read(r,M[i]);keep=[any(sim(x,g) for x in [M[i]]) or g.lower() in M[i].lower() for g in r['gold']]
    print(i+1,'VÀNG',r['gold'],'đoạn',r['sup'],'| có trong memory',keep,'| gemma đọc:',p[:50],em(p,r),'| Claude:',A[i],em(A[i],r),flush=True)
