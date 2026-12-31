"""Codex 86: chứng nhận rỗng (không ngưỡng nào khớp cả hai lần ghi mà bao hộp vẫn nhận) và mất tương quan."""
import exec13 as E
E.SRC=open('setexec2.py').read()
c='''def shop(s,e):
    if s['t']['a']['z']==1:
        a=__g('g0',0,0,'>=');b=__g('g1',0,0,'>=');return [['t','a','x',int(a==b)]]
    return [['t','a','x',7]]'''
s0={'t':{'a':{'x':9,'z':0}}};A=dict(id=1,writer='agent',input=dict(table='t',id='a',field='z',value=1),writes=[['t','a','z',1]]);S=lambda i,x:dict(id=i,writer='shop',input={'k':1},writes=[['t','a','x',x]])
o={'g0':'>=','g1':'>='}
for nm,L,rt in(('rỗng: x=1 rồi x=0',[A,S(2,1),S(3,0)],7),('tương quan: x=1, hỏi lại',[dict(A,writer='user'),S(2,1)],1)):
    r=E.srun([dict(code=c,ops=o,hist=[],s0=s0,E=L,rt={'t':{'a':{'x':rt,'z':0 if rt==7 else 1}}},skip=[1] if rt==7 else [])])[0];print(nm,'| bác',r['badq'],'| số trạng thái',r['n'],'| nhân chứng khớp nhật ký',r['gan'][0],r['giua'][0],'→',('NHẬN' if r['n']==1 and not r['badq'] else 'từ chối'),'theo luật cũ;',('nhận' if r['n']==1 and not r['badq'] and r['gan'][0] else 'từ chối'),'khi đòi nhân chứng')
