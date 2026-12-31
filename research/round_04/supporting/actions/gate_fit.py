"""Khớp cổng đọc 3 tín hiệu trên TOÀN BỘ E2 (dữ liệu phát triển) rồi đóng băng ra gate.json. Chạy một lần."""
import sys,os,json,math
H=os.path.dirname(os.path.abspath(__file__));os.chdir(H+'/../stopping');sys.path.insert(0,'.')
from est import newton,ALL
f=newton([x['F']['G'][:3] for x in ALL],[x['det'] for x in ALL]);lg=lambda p:math.log(p/(1-p));b=lg(f([0,0,0]));w=[lg(f([float(i==k) for i in range(3)]))-b for k in range(3)]
json.dump(dict(b=b,w=w,theta=.05,n=len(ALL),feat=['loc: điểm BM25 cao nhất của đoạn CHƯA có trong sổ / điểm cao nhất','min(t,8)/8, t = số truy vấn đã phát','độ giống Jaccard cao nhất với truy vấn cũ']),open(H+'/gate.json','w'),ensure_ascii=False,indent=1);print(b,w)
