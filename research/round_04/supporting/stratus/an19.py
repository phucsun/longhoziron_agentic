import json,sys
D={w:[json.loads(l) for l in open(f'ep19_{w}.jsonl')] for w in sys.argv[1:]}
ks=[k for k in D[sys.argv[1]][0] if '|' in k]
print(f"{'cấu hình':18s}"+''.join(f"{w+': phủ% / sai% / cơ chế có sai / ms':>44s}" for w in D))
for k in ks:
    o=f'{k:18s}'
    for w,R in D.items():
        L=[(r['seed'],r[k]) for r in R if r[k]];can=sum(r['khong|None|0'][0] for r in R);ok=sum(x[1] for _,x in L);su=sum(x[2] for _,x in L);sa=sum(x[3] for _,x in L);ms=sum(x[4] for _,x in L)/len(L)
        o+=f"{100*ok/can:20.1f} /{100*sa/max(1,su):6.2f} /{len({s for s,x in L if x[3]}):3d} /{ms:6.0f}"
    print(o)
