"""Quỹ đạo E2 (PARSER) và B1 dựng lại thống nhất: mỗi truy vấn -> đoạn lead nhận mảnh, điểm BM25. Nhãn vàng chỉ để chấm."""
import json,sys,os
H=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[H+'/../actions'];cw=os.getcwd()
import ax1,loop as L
O,E,CT=ax1.load();IX={i:L.IX(c) for i,c in CT.items()};TY={o['id']:o['type'] for o in O};GO={o['id']:set(o['g']) for o in O}
def traj(f):
    T={}
    for l in open(H+'/../parser_pilot/'+f):
        e=json.loads(l);i=e['id'];ix=IX[i];R=[]
        for r in e['A']['rounds']:
            new=set()
            for a,d in r['found'].items():new|=ix.src(d,int(a[6:]))
            s=ix(r['q']);m=max(s) or 1;R.append(dict(q=r['q'],led=new,hot=[j for j in sorted(range(ix.N),key=lambda j:-s[j]) if s[j]>0 and s[j]>=.7*m],s=[x/m for x in s],found=r['found']))
        T[i]=dict(R=R,ok=e['A']['strict'],st=e['A']['status'],F=e['F']['strict'],G=e['G']['strict'],q=e['q'],gold=e['gold'],pred=e['A']['pred'])
    return T
