"""Đối chứng không LLM cho bộ phát hiện: chỉ đếm mảnh. Cùng 83 câu."""
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from an_plan2 import R,I
P=[R['P'][i] for i in I];n=len(P)
for nm,f in((f'số mảnh < {c}',lambda x,m,c=c:m<c) for c in(2,3,4)):print(nm,'| khi thiếu',sum(f(x,x['k']) for x in P),'| khi đủ',sum(f(x,x['n']) for x in P))
f=lambda x,m:m<len(x['plan']);print('số mảnh < số bước của kế hoạch model | khi thiếu',sum(f(x,x['k']) for x in P),'| khi đủ',sum(f(x,x['n']) for x in P),'/',n)
