"""entity() thật trong links.py trên MuSiQue diag và E2/B1, đối chiếu với số ở ent.txt."""
import ent as X;from name_gap import *
D=json.load(open('../parser_pilot/data/musique16k_diag.json'));h=n=0
for r in D:
    ix=L.IX(r['context']);num=[int(re.match(r'Paragraph (\d+):',b)[1]) for _,b in ix.fl];S=[];A=[]
    for k,x in enumerate(r['hops']):
        j=num.index(int(x['doc']))
        if k and j not in S:n+=1;h+=j in V.entity(A[::-1],ix,set(S),bm(ix,r['input']+' '+' '.join(A),set(S)))
        S.append(j);A.append(x['a'])
print('MuSiQue diag',h,n,f'{100*h/n:.0f}%')
