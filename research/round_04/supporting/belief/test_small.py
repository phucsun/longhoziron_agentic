"""Phản ví dụ nhỏ nhất, tính bằng vét cạn."""
from itertools import permutations
# (a) ba thế giới: cần {1,2} (.4), {3,4} (.3), {3,5} (.3); 2 lượt, phát hiện hoàn hảo, thích nghi
W=[(.4,{1,2}),(.3,{3,4}),(.3,{3,5})]
def best(b,S,first=None):
    if b==0: return sum(p for p,n in W if S[1]!=None and n<=S[0] and all((c in n)==(c in S[1]) for c in S[0]))
    def cont(c):
        o=0
        for hit in(1,0):
            S2=(S[0]|{c},S[1]|({c} if hit else set()))
            if any(all((x in n)==(x in S2[1]) for x in S2[0]) for _,n in W): o+=best(b-1,S2)
        return o
    return cont(first) if first else max(cont(c) for c in range(1,6) if c not in S[0])
opt=best(2,(frozenset(),frozenset()));g=best(2,(frozenset(),frozenset()),3)      # greedy phủ chọn 3 (biên .6 > .4)
assert abs(opt-.4)<1e-9 and abs(g-.3)<1e-9;print('greedy phủ',g,'< tối ưu',opt)
# (b) hai đoạn bổ sung, giá .2: lợi riêng 0 => greedy dừng (0); đọc cả hai .6
assert max(0,-.2)==0 and abs(1-.4-.6)<1e-9
# (c) dừng cận thị: hai vị trí đều nhau, d=1, giá .6: lợi bước đầu .5-.6<0 nhưng đọc tới khi trúng 1-.6*1.5=.1
assert .5-.6<0<1-.6*1.5;print('ĐẠT')
