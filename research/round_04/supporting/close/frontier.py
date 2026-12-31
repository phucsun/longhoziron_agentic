"""Biên thực thể: đoạn CHƯA xem mà tiêu đề được nhắc trong mảnh đã nhận (hoặc trong câu hỏi). Không dùng nhãn để tính biên; nhãn chỉ để chấm."""
from common_log import *
import re
from run import norm
ST=set('the a an of in on at for to and or film album song movie book band series tv episode season novel musician actor politician american british city county river state'.split())
TI={}
def titles(ix):
    o=[]
    for p in ix.P:
        t=p.split('\n')[0];b=norm(re.sub(r'\([^)]*\)','',t));c=norm(re.sub(r'\([^)]*\)','',t).split(',')[0]);o.append({x for x in(b,c) if len(x)>=4 and any(w not in ST and not w.isdigit() for w in x.split())})
    return o
def frontier(ix,text,seen,T=None):
    T=T or titles(ix);x=f' {norm(text)} ';return [j for j in range(ix.N) if j not in seen and any(f' {a} ' in x for a in T[j])]
txt=lambda R:' '.join(str(d.get('evidence') or d.get('raw_response') or '')+' '+str(d.get('answer') or '') for r in R for d in r['found'].values())
if __name__=='__main__':
    r=lambda *F:{(p:=l.strip().split('|'))[1]:p for f in F for l in open('../actions/'+f) if l.count('|')>=4};A,B=r('labels_claude.txt','labels20_claude.txt'),r('labels_codex.txt','labels20_codex.txt')
    TT={i:titles(ix) for i,ix in IX.items()}
    for f in('e2.jsonl','e2s.jsonl'):
        T=traj(f);print('\n==',f);tab={}
        for i,x in T.items():
            S=set().union(set(),*[a['led'] for a in x['R']]);ok=x['ok'];fe=frontier(IX[i],txt(x['R']),S,TT[i]);fq=frontier(IX[i],x['q']+' '+txt(x['R']),S,TT[i]);miss=GO[i]-S
            c=('đúng' if ok else 'sai: chấm/kho' if A.get(i,'0000')[3] in('EVA','COR') and B.get(i,'0000')[3] in('EVA','COR') else 'sai: sửa được' if i in A else 'sai mới')+('' if x['st']=='answered' else ' (hết lượt)')
            tab.setdefault(c,[]).append((i,fe,fq,miss))
        for c,X in sorted(tab.items()):
            m=[z for z in X if z[3]];print(f'{c:28s} {len(X):3d} câu | biên từ mảnh khác rỗng {sum(bool(z[1]) for z in X)}, TB {sum(len(z[1]) for z in X)/len(X):.2f} đoạn | +câu hỏi {sum(bool(z[2]) for z in X)}, TB {sum(len(z[2]) for z in X)/len(X):.2f} | thiếu đoạn vàng {len(m)}, biên(mảnh+câu hỏi) chứa đoạn vàng thiếu {sum(bool(z[3]&set(z[2])) for z in m)}, chứa hết {sum(z[3]<=set(z[2]) for z in m)}')
        for z in tab.get('sai: sửa được',[]):print('   ',z[0],A[z[0]][3],B[z[0]][3],'biên',[IX[z[0]].P[j].split('\n')[0][:28] for j in z[2]],'thiếu vàng',[IX[z[0]].P[j].split('\n')[0][:28] for j in z[3]])
