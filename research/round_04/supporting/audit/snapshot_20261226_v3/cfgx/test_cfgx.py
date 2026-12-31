import os,json,sys
os.environ['FAKE']='1'
import cfgx as X
Z=X.Z;K=['Paragraph 1: Alice was born in Paris in 1901. She sang.\n\nParagraph 2: Bob lives in Rome.'];gp=['Alice was born in Paris in 1901. She sang.']
J=lambda e:json.dumps(dict(evidence=e,answer='x'))
m=X.meas([[[J('Alice was born in Paris in 1901.')]],[['Unknown']]],K,gp);assert m['phu']==.5 and m['du']==.5 and m['dung']==1 and m['nguyenvan']==1 and m['im']==.5 and m['lap']==.5,m
m=X.meas([[[J('alice was BORN in Paris in 1901.')]]],K,gp);assert m['phu']==1 and m['nguyenvan']==0,m      # khớp nới nhưng không nguyên văn
m=X.meas([[[J('Bob lives in Rome.')]]],K,gp);assert m['phu']==0 and m['dung']==0 and m['im']==0,m
# hiệu ứng: dựng bảng có temperature +10, penalty −4, tương tác +6
M={(i,c):{'phu':.5+.1*t-.04*p+.06*t*p} for i in 'ab' for c,t,p in(('c0',0,1),('c1',0,0),('c2',1,0),('c3',1,1))};_,E=X.eff(M,'ab','phu');r=lambda k:round(sum(E[k])/2,6)
assert r('tương tác')==.06 and r('temperature')==.13 and r('penalty')==-.01,(r('tương tác'),r('temperature'),r('penalty'))
assert len({X.key('p',5,X.OPT[c],r) for c in X.OPT for r in(0,1)})==6 and X.OPT['cP']['top_k']==0
assert len(X.half())==12 and set(X.half())<=set(Z.pick()) and len(Z.pick())==24
# khép kín: R5 không bao giờ gọi reader; PARSER có gọi; penalty đi tới lead
L=[]
def G(p,mx,o,rep):
    L.append((mx,o['presence_penalty'],rep))
    if mx==512: return 'Unknown'
    return '<answer>zzz</answer>' if p.count('<tool_response>')>0 and 'assistant' in p[p.rfind('<tool_response>'):] else '<tool_call>\n{"name": "query_agents", "arguments": {"query": "Who is the director?"}}\n</tool_call>'
X.FAKE_GEN=G;i=Z.pick()[0]
e=X.episode(i,'R5',0,1);assert not any(a==512 for a,_,_ in L) and {b for _,b,_ in L}=={0},L;assert len(e['rounds'])==1 and len(e['rounds'][0]['found'])==5,e['rounds'];L.clear()
assert X.dao({'a':(5,1,9),'b':(-5,-9,-1)})=='xác nhận' and X.dao({'a':(5,-1,9),'b':(-5,-9,-1)})=='có thể' and X.dao({'a':(5,1,9),'b':(1,-1,3)})=='không thấy' and 'bất đồng' in X.phan('xác nhận','có thể') and X.kc('+1.0 [-2.0; +3.5] thắng 1 thua 0')==(1,-2,3.5)
e=X.episode(i,'PA',1.5,2);assert sum(a==512 for a,_,_ in L)==len(Z.KS(i)) and {b for _,b,_ in L}=={1.5} and e['sub_em']==0;print('ĐẠT')
