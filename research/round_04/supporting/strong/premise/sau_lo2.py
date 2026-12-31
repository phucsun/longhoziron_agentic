"""THĂM DÒ. Sửa sau_lo.py theo Codex 76: chỉ trừ phép kiểm cho tiền đề còn bước trong phần đang xét; độ nhạy: một phép kiểm cho mọi tiền đề cùng c; reason_quote phải nằm trong đề hoặc bước <= c."""
import sys,os,json,io,contextlib,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):import an
nz=an.nz;PR={}
for i in an.X:PR[i]=an.prem.steps(an.prem.row(i)['trajectory'])
for b in('claude','codex'):
    J={(q:=json.loads(l))['i']:q['js'] for l in open(f'{an.H}/nhan_{b}.jsonl')};Z=[];late=0
    for x in an.A[b]:
        h,S=PR[x['i']];n=x['n'];full=nz('\n'.join(h)+'\n'.join(a+'\n'+o for a,o in S));lo=x['loop'];Q=[]
        for p in J[x['i']]['premises']:
            q=nz(p.get('false_quote') or '')
            if p['type']=='D' or len(q)<15 or q not in full:continue
            ok=lambda L:{int(s) for s in L or [] if 1<=int(s)<=n};s=ok(p['w_sure']);g=ok(p['w_wide'])|s;d=p.get('d');c=p.get('c') or 1
            t=nz('\n'.join(h)+'\n'.join(a+'\n'+o for a,o in S[:c]));r=nz(p.get('reason_quote') or '')
            if r and r in full and r not in t:late+=1
            if not r or r not in t:s=set()
            Q.append((s-lo,g-lo,{k for k in g-lo if d is None or k<=d},c))
        def net(j,grp):
            W=set().union(*[p[j] for p in Q]) if Q else set();K=[p[3] for p in Q if p[j]];return max(0,len(W)-(len(set(K)) if grp else len(K)))
        Z.append(x|{f'{j}{g}':net(j,g) for j in(0,1,2) for g in(0,1)})
    print(b,'trích lý do chỉ xuất hiện sau c:',late)
    for j,nm in((0,'chắc'),(1,'rộng'),(2,'trước/tại lộ')):
        for g,gn in((0,'trừ theo tiền đề'),(1,'trừ theo điểm kiểm c')):
            F=lambda x:x[f'{j}{g}'];L=[an.f([y for y in Z if y is not x],F,an.n_) for x in Z];print(f"  {nm:13s} ròng, {gn:22s} {an.f(Z,F,an.n_):5.1f}%  bỏ-một {min(L):.1f}–{max(L):.1f}")
