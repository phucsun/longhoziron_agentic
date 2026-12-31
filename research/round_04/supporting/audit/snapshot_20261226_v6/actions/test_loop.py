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
for a in L.ARMS:see=[];o[a]=L.run(r,a,mk(S,see))|dict(see=see);print(f"{a:11s}",o[a]['status'],len(o[a]['rounds']),'vòng',o[a]['pred'],'mở',o[a]['opened'],o[a]['use'].get('read_n'),'lượt đọc')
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
print('ĐẠT')
