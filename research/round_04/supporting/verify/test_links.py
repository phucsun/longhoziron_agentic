"""Test bộ kiểm mắt xích bằng model giả; không GPU."""
import sys;sys.path.insert(0,'../actions')
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from test_loop import *
V=L.V;import json
ix=L.IX(r['context']);F=[(ix.fl[0][0],{'evidence':P[0].split('\n')[1],'answer':'Ham Fadden'},P[0].split('\n')[1]),(ix.fl[61][0],{'evidence':'Ham Fadden was an American director of films.','answer':'America'},'Ham Fadden was an American director of films.'),(ix.fl[0][0],{'evidence':'a sentence that nobody ever wrote anywhere','answer':'Paris'},'a sentence that nobody ever wrote anywhere')]
def sts(*z):return [x['state'] for x in V.states([dict(zip(('need','value','fragment','against'),a)) for a in z],F,ix)]
assert sts(('director?','Ham Fadden',1,None),('born?','America',2,None),('born?','',2,None),('born?','Oslo',None,None),('born?','Paris',3,None),('director?','Ham Fadden',1,2),('x','Oslo',9,None))==['VERIFIED','INFERRED','MISSING','MISSING','UNVERIFIED','CONTRADICTED','MISSING']
assert sts(('born?','Oslo',2,None))==['VERIFIED']   # giá trị ở phần bị reader cắt của đúng đoạn nguồn
assert V.parse('no json') is None and len(V.parse('x [{"need":"a","value":"b","fragment":1}] y'))==1 and len(V.parse('[{"need":"a","value":"b"},{"need":"c", "value":'))==1
S=V.states([dict(need='Where was Ham Fadden born?',value='America',fragment=2)],F,ix);J,nt=V.target(S,ix,{0},[5,6,7,8,9]);assert J[0]==61 and nt<=3 and len(J)==5
J,nt=V.target([dict(S[0],state='VERIFIED')],ix,{0},[5,6,7,8,9]);assert J==[5,6,7,8,9] and nt==0
def go(arm,verd):
    seen=[];st=[0];ch=[]
    def llm(p,mx):
        if '# Proposed answer' in p:ch.append(p);return [verd,1,1,'stop']
        if '## Question\n\n' in p and 'query_agents' in p:
            st[0]+=1;seen.append(p)
            if st[0]==1:return [call('director of Hold Film'),1,1,'stop']
            return ['<answer>Oslo</answer>' if 'born in Oslo' in p else '<answer>Bergen</answer>',1,1,'stop']
        return mk(S0,[])(p,mx)
    return L.run(r,arm,llm),seen,ch
S0=globals()['S'] if isinstance(globals()['S'][0],str) else [call('director of Hold Film')]*20
v=json.dumps([dict(need='Who directed Hold Film?',value='Ham Fadden',fragment=1,against=None),dict(need='Where was Ham Fadden born?',value='Bergen',fragment=None,against=None)])
for a,n in(('V-state',0),('V-gen',5),('V-tgt',5),('T5-src',1)):
    x,p,ch=go(a,v);k=x['looked'];assert len(p)==3 and len(k['shown'])==n and len(ch)==(a[0]=='V'),(a,k,len(p));assert ('no evidence found' in p[-1])==(a[0]=='V')
    if a=='V-tgt':assert k['shown'][0]==61 and x['pred']=='Oslo' and [s['state'] for s in k['chk']['states']]==['VERIFIED','MISSING'] and 'Oslo' not in ch[0]
    if a=='T5-src':assert k['shown']==[0]
x,p,_=go('V-tgt','rác');assert x['looked']['chk']['states'] is None and len(x['looked']['shown'])==5 and x['looked']['chk']['raw']=='rác'
def go2(ans):
    global r;k=r;r=r|dict(answers=ans);x=go('V-tgt',v)[0];r=k;return x['pred'],x['looked'],x['rounds']
assert go2(['ZZZ'])==go2(['Oslo']),'nhãn vàng ảnh hưởng quyết định'
E=V.entity(['Ham Fadden','unknown','Ham Fadden'],ix,{0},[5,6,7,8,9]);assert E[0]==61 and len(E)==5 and 0 not in E and E[-1] in(5,6,7,8,9)
assert V.entity([],ix,{0},[5,6,7,8,9])==[5,6,7,8,9]
x,p,ch=go('T5-ent',v);assert 61 in x['looked']['shown'] and len(x['looked']['shown'])==5 and x['pred']=='Oslo' and not ch
print('ĐẠT')
