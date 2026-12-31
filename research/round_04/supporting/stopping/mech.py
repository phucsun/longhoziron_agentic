"""Phép thử rẻ của Codex 47 cho cơ chế 'mở trước, đọc sau': trên log E2, đoạn vàng MỚI có nằm trong chunk mà luật chọn đọc không? Quỹ đạo cố định, chỉ chẩn đoán."""
import json,re,sys,os
sys.path[:0]=['../arch_pilot','../parser_pilot'];cw=os.getcwd()
import p8_closed as P8
os.chdir(cw)
CT={f"{s}-{r['index']}":r['context'] for s in('hqa','2wiki') for r in json.load(open(f'../parser_pilot/data/{s}_100.json'))};O=json.load(open('rounds.json'));E={(e:=json.loads(l))['id']:e for l in open('../parser_pilot/e2.jsonl')}
for tau in(.5,.6,.7,.8):
    for vet in(0,1):
        new=got=rd=al=0;bad=set();op=0
        for o in O:
            ix=P8.IX(CT[o['id']]);co=[c for c,_ in ix.fl];L=set();W=set();T=min(6,len(o['R']))
            for r in o['R'][:T]:
                S=ix(r['q']);m=max(S) or 1;H={j for j in range(len(S)) if S[j]>=tau*m and S[j]>0};A=H&(L-W);W|=A;op+=len(A);C={co[j] for j in H-L}
                if vet and not A and not C:C=set(range(len(ix.K)))
                rd+=len(C);al+=len(ix.K);n=(set(r['led'])&set(o['g']))-L;new+=len(n);ok={j for j in n if co[j] in C};got+=len(ok);bad|={o['id']} if n-ok else set();L|={j for j in r['led'] if co[j] in C}
        print(f'τ={tau} {"có đọc vét" if vet else "không vét  "}: đọc {rd}/{al} chunk ({100*rd/al:.0f}%), mở {op} đoạn; giữ {got}/{new} lần nhận đoạn vàng mới ({100*got/new:.0f}%), câu bị mất {len(bad)} (PARSER đang đúng {sum(o["strict"] for o in O if o["id"] in bad)})')
