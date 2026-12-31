"""Phát lại nhánh F/G/GF từ cache và chấm lại bằng công thức của mã gốc."""
import io,contextlib,os
with contextlib.redirect_stdout(io.StringIO()): exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'replay_e2.py')).read())
e2.gen=g0;bad=0;miss=0;t=0
for e in E:
    r=D[e['id']];gold='\n\n'.join(r['P'][i] for i in r['g']);f=e2.fnd(e['A'])
    for k,ev in(('F',f),('G',gold),('GF',gold+'\n\n'+f)):
        t+=1
        try:o=e2.oneshot(r['q'],ev)
        except LookupError: miss+=1;continue
        p=e2.final(o,r['a']);bad+=dict(pred=p,out=o)|e2.sc(p,r['a'])!=e[k]
print('F/G/GF:',t,'kết quả | khác',bad,'| thiếu cache',miss)
