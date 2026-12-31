"""THĂM DÒ, HẬU NGHIỆM. Bước thừa (W_rong) nằm trước/tại hay sau bước lộ. Bước thuộc nhiều tiền đề: tính 'trước' nếu có BẤT KỲ tiền đề nào chưa lộ tại đó (thiên về giả thuyết kiểm sớm)."""
import sys,os,json,io,contextlib,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
with contextlib.redirect_stdout(io.StringIO()):import an
J={b:{(q:=json.loads(l))['i']:q['js'] for l in open(f'{an.H}/nhan_{b}.jsonl')} for b in('claude','codex')}
for b in J:
    Z=[]
    for x in an.A[b]:
        pre=set();full=an.nz('\n'.join(an.prem.steps(an.prem.row(x['i'])['trajectory'])[0])+'\n'.join(a+'\n'+o for a,o in an.prem.steps(an.prem.row(x['i'])['trajectory'])[1]))
        for p in J[b][x['i']]['premises']:
            q=an.nz(p.get('false_quote') or '')
            if p['type']=='D' or len(q)<15 or q not in full:continue
            d=p.get('d');pre|={int(s) for s in set(p['w_wide'])|set(p['w_sure']) if 1<=int(s)<=x['n'] and (d is None or int(s)<=d)}
        Z.append(x|dict(pre=pre,post=x['rong']-pre,prs=(pre-x['loop'])))
    r=random.Random(47)
    for k,g in(('trước/tại lúc lộ',lambda x:len(x['pre'])),('  trong đó đúng bước a..d, bỏ lặp',lambda x:len(x['prs'])),('sau khi đã lộ',lambda x:len(x['post'])),('  sau lộ, bỏ lặp',lambda x:len(x['post']-x['loop']))):
        B=sorted(an.f([y for t in an.PI for y in r.choices([x for x in Z if x['t']==t],k=12)],g,an.n_) for _ in range(1000));print(b,k,f"{an.f(Z,g,an.n_):.1f}% [{B[25]:.0f};{B[975]:.0f}]")
    g=lambda x:max(0,len(x['prs'])-sum(bool(p[1]) for p in x['P']));L=[an.f([x for x in Z if x is not y],g,an.n_) for y in Z];print(b,'trước lộ, bỏ lặp, trừ phép kiểm',f"{an.f(Z,g,an.n_):.1f}% bỏ-một {min(L):.1f}–{max(L):.1f}")
