"""Phép nối trên bộ (quan hệ, chủ thể, giá trị, nguồn). Kế hoạch: list bước, mỗi bước {'refs':[bước được tham chiếu], 'const':hằng hoặc None}.
Phép gán đầy đủ = chọn MỘT bộ cho mỗi bước sao cho mọi tham chiếu khớp với giá trị của bước đó. Giữ mọi phép gán, không chốt sớm. Giá trị thiếu không bao giờ nối."""
import re
NONE={'','none','null','unknown','n a','na','any','not stated','not mentioned'}
def key(s,ty=()):
    t=re.sub(r"[^\w\s]",' ',str(s).lower());t=' '.join(t.split());return re.sub(r'^(?:the|a|an)\s+','',t)
def parse(text,k):   # 'i | chủ thể | giá trị', chấp nhận gạch đầu dòng và viền bảng; số quan hệ phải đứng một mình
    o=[]
    for l in text.splitlines():
        z=[a.strip(' *`') for a in re.sub(r'^\s*[-*•]\s+','',l).strip().strip('|').split('|')]
        if len(z)!=3 or not re.fullmatch(r'(?:relation\s*)?\d+\.?',z[0],re.I):continue
        i=int(re.search(r'\d+',z[0])[0])
        if 1<=i<=k and key(z[1]) not in NONE and key(z[2]) not in NONE:o.append((i,z[1],z[2]))
    return o
def solve(plan,T,same=lambda a,b:key(a)==key(b)):
    """trả list phép gán {bước:(chủ thể,giá trị,...)}; bộ trùng (sau chuẩn hoá) chỉ tính một lần"""
    by={i:[] for i in range(1,len(plan)+1)}
    for t in T:
        if t[0] in by and key(t[1]) not in NONE and key(t[2]) not in NONE and not any(key(t[1])==key(u[1]) and key(t[2])==key(u[2]) for u in by[t[0]]):by[t[0]].append(t)
    A=[{}]
    for i,p in enumerate(plan,1):
        A=[a|{i:t} for a in A for t in by[i] if (all(r in a and same(t[1],a[r][2]) for r in p['refs']) if p['refs'] else same(t[1],p['const']))]
        if not A:return []
    return A
def answers(plan,T,**k):return sorted({key(a[len(plan)][2]) for a in solve(plan,T,**k)})
def cut(plan,T,same=lambda a,b:key(a)==key(b)):
    """bước đầu tiên làm đứt phép nối, cùng các giá trị bên trái đã tới được; None nếu nối đủ"""
    for i in range(1,len(plan)+1):
        if not solve(plan[:i],T,same):
            L=solve(plan[:i-1],T,same) if i>1 else [{}];return i,sorted({a[r][2] for a in L for r in plan[i-1]['refs']}) if plan[i-1]['refs'] else [plan[i-1]['const']]
    return None
