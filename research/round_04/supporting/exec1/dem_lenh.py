"""Đếm lệnh ghi thực sự có trong EXEC-2/3 (chẩn đoán sau khi chạy)."""
import json,glob,re,collections
W=('set_address','apply_coupon','change_carrier')
for f in sorted(glob.glob('ep[23]_*.jsonl')):
    R=collections.defaultdict(list)
    for l in open(f):
        z=json.loads(l);k=tuple(str(z[x]) for x in('arm','cue','log','kind','nhat_ky') if x in z);S=set()
        for a in z.get('turns',[]):
            for m in re.finditer(r'\{[^{}]*\}',a):
                try:c=json.loads(m[0])
                except Exception:continue
                if c.get('tool') in W:S.add((c['tool'],c.get('order')))
        R[k].append(len(S))
    for k,v in R.items():print(f,k,v)
