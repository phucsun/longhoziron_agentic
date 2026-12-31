"""Kiểm prompt nhánh E của phát lại trùng từng ký tự với e2.oneshot, không import e2 (e2 mở cache2 để ghi khi import)."""
import re,os
def check(m):
    s=open(os.path.join(m.PP,'e2.py')).read();b=re.search(r"def oneshot\(q,ev\):\n    p=(.*)\n",s)[1];q,ev='Q?','- ev';assert eval(b,{'q':q,'ev':ev})==m.oneshot_p(q,ev,m.ANS),'prompt khác e2.oneshot'
    f={};exec(re.search(r"(def fnd\(A\):\n(?:    .*\n)+)",s)[1],f);R=[dict(q='a',found={'agent_1':{'evidence':'x','answer':'y'},'agent_2':{'raw_response':'z'}}),dict(q='a',found={'agent_1':{'evidence':'x','answer':'y'}})];assert f['fnd'](dict(rounds=R))==m.fnd(R) and f['fnd'](dict(rounds=[]))==m.fnd([]),'fnd khác'
    s0={};exec("from run import norm,strict,sub_em\n"+re.search(r"(def sc\(p,G\):.*\n)",s)[1],s0);G=['No','a','Tokyo'];assert all(s0['sc'](p,G)==m.scores(p,G) for p in('no','Tokyo city','a b','x')),'chấm khác'
