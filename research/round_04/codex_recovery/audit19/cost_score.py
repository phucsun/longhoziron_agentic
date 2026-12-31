from tally import *
for i in [304,305]:
    data=rows(here/f'cost{i}')
    assert len(data)==5
    for a in ['wait','restart','D30','D115']:
        r=data['multi',a,i]
        x=score(r,data['multi','control',i])
        print(i,a,'ok',x['ok'],'harm',x['harm'],'restarts',x['restart'],'down',round(x['down'],2),'latency',round(x['elapsed'],2),'queries',x['queries'],'commands',x['commands'],'success@30/115',*[int(x['ok'] and x['elapsed']<=d) for d in (30,115)])
