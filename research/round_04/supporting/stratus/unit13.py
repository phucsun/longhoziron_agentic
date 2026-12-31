"""Bảy loại lỗi + phản ví dụ Codex 84. Mỗi ca: cơ chế thật, chương trình suy ra (khớp lịch sử), x lịch sử, x phản thực."""
import exec11 as Y,exec13 as E
def w(fn,xs,xq,z=None):
    ns={};exec(fn,ns);s0=dict(t=dict(a=dict(x=0,z=0,y=0)));ev=[];i=0
    def st(vals):
        nonlocal i;out=[]
        for v in vals:
            for f,q in v.items():i+=1;out.append(dict(id=i,writer='user',input=dict(table='t',id='a',field=f,value=q)))
            i+=1;out.append(dict(id=i,writer='shop',input={}))
        return out
    H=st(xs);h=H+[dict(id=998,writer='agent',input=dict(table='t',id='a',field='x',value=0))]
    def run(L):
        s=Y.X.copy.deepcopy(s0)
        for e in L:
            W=ns['shop'](s,e) if e['writer']=='shop' else [['t','a',e['input']['field'],e['input']['value']]]
            e['writes']=[list(q) for q in W];Y.X.put(s,W)
        return s
    run(H);Q=st([xq]);return dict(s0=s0,E=H,Q=Q,rt=run([dict(e) for e in Q]))
def F(body):return "def shop(s,e):\n    r=s['t']['a'];x=r['x'];z=r['z']\n    "+body.replace(';;','\n    ')+"\n    return [['t','a','y',y]]"
L=[dict(x=v) for v in(0,3,40,100)]
C=[('nhánh đã biết, chưa thử (đúng)','y=2*x if x>100 else x+10','y=2*x if x>100 else x+10',L,dict(x=150)),
('ngưỡng sai (true >70, suy ra >90)','y=2*x if x>70 else x+10','y=2*x if x>90 else x+10',[dict(x=v) for v in(0,3,40,60,100)],dict(x=80)),
('loại điều kiện sai (!= so với <)','y=1 if x!=0 else 0','y=1 if x<0 else 0',[dict(x=0),dict(x=-3)],dict(x=5)),
('tham số lá sai','y=2*x','y=3*x',[dict(x=0)],dict(x=1)),
('thiếu nhánh (ví dụ người dùng)','y=2*x if x>100 else x+10','y=x+10',L,dict(x=150)),
('thiếu biến','y=x+z','y=x',L,dict(x=5,z=4)),
('phụ thuộc sai (z=x trong lịch sử)','y=x','y=z',[dict(x=1,z=1),dict(x=7,z=7)],dict(x=2,z=9)),
('cơ chế ngoài không ghi','y=x+(e["id"]>5)','y=x',[dict(x=1),dict(x=2)],dict(x=3)),
('Codex 84: nhánh trùng ghi','y=x*(x-2) if x>2 else 0','y=x*(x-2) if x>-1 else 0',[dict(x=0)],dict(x=1))]
if __name__=='__main__':
    for nm,t,p,xs,xq in C:
        v=w(F(t),xs,xq);c=Y.inst(F(p));H=[dict(id=e['id'],writer=e['writer'],input=e['input'],writes=e['writes']) for e in v['E']];o=Y.runs([dict(code=c,s0=v['s0'],E=H,skip=[],check=1,log=1),dict(code=c,s0=v['s0'],E=v['Q'],skip=[],check=0,log=1)])
        r=E.srun([dict(code=c,hist=[[v['s0'],H]],s0=v['s0'],E=v['Q'],skip=[],own=0)])[0]
        print(f"{nm:36s} khớp lịch sử {o[0]['bad']==0} | phản thực đúng {o[1]['s']==E.J(v['rt'])!s:5} | chứng chỉ cũ {'CỜ' if Y.flags(o[0]['log'],o[1]['log']) else 'nhận'} | chạy theo tập: {r['n']} kết quả {[*{str(q[0]) for q in r['ambval']}][:1] if r['amb'] else ''} -> {'nhận' if r['n']==1 else 'từ chối'}")
