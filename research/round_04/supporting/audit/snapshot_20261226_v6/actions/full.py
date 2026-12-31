import json,re,os,sys
sys.path[:0]=['../stopping','../arch_pilot','../parser_pilot'];cw=os.getcwd()
import p8_closed as P8
os.chdir(cw)
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'../parser_pilot/data/{s}_100.json'))}
O={o['id']:o for o in json.load(open('../stopping/rounds.json'))};E={(e:=json.loads(l))['id']:e for l in open('../parser_pilot/e2.jsonl')}
for i in sys.argv[1:]:
    P=[b for _,b in P8.IX(CT[i]).fl];print('##',i,E[i]['gold'][:3])
    j=O[i]['g'][-1] if i!='2wiki-6211' else O[i]['g'][1]
    for j in O[i]['g']:
        x=re.sub(r'\s+',' ',P[j])
        for m in re.finditer(r'[^.]*\b(born|birth|died|death|buried|burial|cremat|tomb|Palmilla|Szprotawa|Boston|Moscow|Baltimore|Santiago|citizen|Canad)\b[^.]*\.?',x):print('  -',m[0].strip()[:300])
