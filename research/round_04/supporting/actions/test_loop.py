"""Test vòng kín bằng model giả có kịch bản; không GPU."""
import json,re,loop as L
doc=lambda n,t:f'Document {n}:\n{t}'
fill=[f'Filler {i}\n'+' '.join(f'w{i}x{k}' for k in range(260)) for i in range(60)]
P=['Hold Film\nHold Film is a 1934 film directed by Ham Fadden and written by Dud Nichols.','Ham Fadden\nHam Fadden was an American director of films. He grew up near the sea. He was born in Oslo to a teacher.']
r=dict(id='x',input='Where was the director of Hold Film born?',answers=['Oslo'],context='\n'.join(doc(i+1,p) for i,p in enumerate(P[:1]+fill+P[1:])))
call=lambda q:f'<tool_call>\n<function=query_agents>\n<parameter=query>\n{q}\n</parameter>\n</function>\n</tool_call>'
def mk(script,see):
    n=[0]
    def llm(p,mx):
        if '# Evidence' in p:
            see.append(p);a='Oslo' if 'born in Oslo' in p else 'America';return [f'<answer>{a}</answer>'+('Decision: CONTINUE' if 'Decision' in p else ''),len(p)//4,5,'stop']
        if '## Question\n\n' in p and 'query_agents' in p:o=script[min(n[0],len(script)-1)];n[0]+=1;return [o,len(p)//4,9,'stop']
        q=p.split('**Question:**')[1][:200]
        if 'Hold Film is a' in p and 'Hold' in q:return ['{"evidence":"Hold Film is a 1934 film directed by Ham Fadden","answer":"Ham Fadden"}',9,9,'stop']
        if 'Ham Fadden was' in p and 'Hold' not in q:return ['{"evidence":"Ham Fadden was an American director of films.","answer":"unknown birthplace"}',9,9,'stop']
        return ['Unknown',9,1,'stop']
    return llm
S=[call('director of Hold Film'),call('Ham Fadden born birthplace')]+[call('Ham Fadden birthplace')]*20
o={}
for a in [z for z in L.ARMS if z!='T5-orac']:see=[];o[a]=L.run(r,a,mk(S,see))|dict(see=see);print(f"{a:11s}",o[a]['status'],len(o[a]['rounds']),'vòng',o[a]['pred'],'mở',o[a]['opened'],o[a]['use'].get('read_n'),'lượt đọc')
assert o['PARSER']['status']=='max_iter' and o['PARSER']['pred']=='No answer found' and len(o['PARSER']['rounds'])==16
assert o['PARSER']['ledger']!=o['B1']['ledger'],'bản gốc phải mất mảnh có chữ unknown'
assert o['B1F']['pred']=='America' and o['CAP6']['use']['lead_n']==6 and o['G3F']['use']['read_n']<o['B1F']['use']['read_n']
c=o['CLOSE'];assert c['status']=='closed' and len(c['rounds'])==5 and c['strict']==1 and c['opened']==[0,61],c   # v3 mở, v4 và v5 hụt -> kết luận
assert o['MISS2']['status']=='closed' and len(o['MISS2']['rounds'])==4 and o['MISS2']['strict']==0
assert o['SAME']['status']=='same' and len(o['SAME']['rounds'])==2 and o['JUDGE']['status']=='max_iter'
assert '[Source passage]' in o['CLOSE']['see'][-1] and '[Source passage]' not in o['CLOSE-fo']['see'][-1]
h=lambda a:L.run(r,a,mk([S[0],'<answer> Oslo, Norway.\n</parameter>\n</function>\n</tool_call>'],[]))
assert h('B1F')['pred'].startswith('Oslo') and h('B1F')['status']=='answered' and h('B1')['status']=='max_iter'
assert L.run(r|dict(answers=['ZZZ']),'CLOSE',mk(S,[]))['pred']==c['pred'],'nhãn vàng ảnh hưởng quyết định'
def blind(script):   # reader luôn trả Unknown ở đoạn cần: chỉ mở nguồn mới cứu được
    f=mk(script,[]);return lambda p,mx:['Unknown',9,1,'stop'] if 'Ham Fadden was' in p and '**Question:**' in p else f(p,mx)
b=L.run(r,'CLOSE',blind(S));v=L.run(r,'CLOSE-v1',blind(S));m=L.run(r,'MISS2',blind(S))
assert b['strict']==1 and b['status']=='closed' and v['strict']==0 and m['strict']==0,(b['pred'],v['pred'],m['pred'])
for x in(b,c):   # không bao giờ đóng khi còn đoạn điểm cao chưa xem; mỗi đoạn mở một lần
    op=[j for z in x['rounds'] for j in z['opened']];assert len(op)==len(set(op));ix=L.IX(r['context']);z=x['rounds'][-1];s=ix(z['q']);assert {j for j in range(ix.N) if s[j]>=.7*max(s)>0}<=set(x['ledger'])
# look: đáp án đầu sai vì chưa mở đoạn được nhắc tên; link phải đưa đúng đoạn, đúng 5 đoạn, một lần; none không đưa đoạn nào
def lk(arm):
    seen=[];st=[0]
    def llm(p,mx):
        if '## Question\n\n' in p and 'query_agents' in p:
            st[0]+=1;seen.append(p)
            if st[0]==1:return [call('director of Hold Film'),1,1,'stop']
            return ['<answer>Oslo</answer>' if 'born in Oslo' in p else '<answer>Bergen</answer>',1,1,'stop']
        return mk(S,[])(p,mx)
    return L.run(r,arm,llm),seen
for a in('T5','T5-check','T5-bm25','T5-link','T5-ans'):
    x,p=lk(a);k=(x['looked'] or {}).get('shown');assert len(p)==(2 if a=='T5' else 3) and x['status']=='answered';assert a!='T5-link' or x['pred']=='Oslo' and k[0]==61 and len(k)==5;assert a not in('T5-bm25','T5-ans') or len(k)==5;assert a!='T5-check' or k==[] and x['pred']=='Bergen'
assert not set(lk('T5-link')[0]['looked']['shown'])&{0},'không đưa lại đoạn đã có mảnh'
x=L.run(r,'T5-link',mk([S[0]]*9,z:=[]));assert x['status']=='max_iter' and len(x['rounds'])==5 and x['pred']=='Oslo' and '[Source passage]' in z[-1]
# Codex 53: trả lời lần đầu đúng lượt trần vẫn phải thấy đoạn; hỏi tiếp sau khi xem thì kết luận vẫn giữ đoạn đã xem
def fin(k,again=False):
    n=[0];see=[];oneshot=[]
    def llm(p,mx):
        if '# Evidence' in p:oneshot.append(p);return ['<answer>Oslo</answer>' if 'born in Oslo' in p else '<answer>America</answer>',1,1,'stop']
        if '## Question\n\n' in p and 'query_agents' in p:
            n[0]+=1;see.append(p)
            if n[0]<k or again and n[0]>k:return [call('director of Hold Film'),1,1,'stop']
            return ['<answer>Oslo</answer>' if 'born in Oslo' in p else '<answer>Bergen</answer>',1,1,'stop']
        return mk(S,[])(p,mx)
    return L.run(r,'T5-link',llm),see,oneshot
x,s_,q_=fin(5);assert x['status']=='answered' and x['pred']=='Oslo' and len(s_)==6 and not q_ and len(x['rounds'])==4
x,s_,q_=fin(4,True);assert x['status']!='answered' and '[Source passage] Ham Fadden' in q_[-1] and x['looked']['first']=='Bergen' and x['pred']=='Oslo' and len(x['rounds'])==5,(x['status'],len(x['rounds']))
x,s_,q_=fin(5,True);assert '[Source passage] Ham Fadden' in q_[-1] and len(x['rounds'])==4
x,s_,q_=fin(99);assert x['looked']['first'] is None and len(x['looked']['shown'])==5 and x['pred']=='Oslo'
E_=[];_o=L.V.entity;L.V.entity=lambda A,*a:(E_.append(list(A)),_o(A,*a))[1];x=lk('T5-last')[0];L.V.entity=_o;assert E_==[['Bergen']]
assert len(x['looked']['shown'])==5
print('ĐẠT')
