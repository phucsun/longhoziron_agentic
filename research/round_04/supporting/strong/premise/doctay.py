import sys,os,json,random;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):import an
A=an.A;X=an.X;Y=an.Y;r=random.Random(47)
z=[k for k in X if not X[k]['P'] and not Y[k]['P']];w=[k for k in X if X[k]['P'] and Y[k]['P']];print('không lỗi',r.sample(z,min(3,len(z))),'có lỗi',r.sample(w,3),'| lệch',[k for k in X if bool(X[k]['P'])!=bool(Y[k]['P'])])
J={b:{(q:=json.loads(l))['i']:q['js'] for l in open(f'{an.H}/nhan_{b}.jsonl')} for b in('claude','codex')}
for k in (50666,78771,59463,33741,5361):
    print('=====',k,X[k]['t'],'n',X[k]['n'],'lặp',sorted(X[k]['loop']))
    for p in J['claude'][k]['premises']:print(' C',p['type'],p['a'],p['c'],p['d'],'|',p['premise'][:170],'|',p['check'][:90],'| rộng',p['w_wide'])
