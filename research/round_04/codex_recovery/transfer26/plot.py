import csv
rows=list(csv.DictReader(open('curve.csv')))
print('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 470" font-family="sans-serif" fill="#15354a"><rect width="800" height="470" fill="white"/>')
def text(x,y,s,size=14,color='#15354a'):
    print(f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}">{s}</text>')
text(36,35,'Rủi ro khi thực thi và độ bao phủ',23)
text(36,60,'96 ca trong lớp · đường nối các ngưỡng MAP · điểm đen là quyết định có chứng nhận')
def X(v):return 84+646*v
def Y(v):return 388-510*v
for i in range(7):
    y=Y(i/10)
    print(f'<path d="M84 {y}H730" stroke="#dee6eb"/>')
    text(43,y+4,f'{10*i}%')
for i in range(6):
    text(X(i/5)-10,410,f'{20*i}%')
for b,c in enumerate(['#9a4b12','#00887a','#3750b5']):
    pts=[(X(float(r['coverage'])),Y(float(r['risk']))) for r in rows if int(r['budget'])==b and r['outside']=='False' and r['risk']]
    print('<polyline fill="none" stroke="'+c+'" stroke-width="2" points="'+' '.join(f'{x},{y}' for x,y in pts)+'"/>')
    for x,y in pts:print(f'<circle cx="{x}" cy="{y}" r="3" fill="{c}"/>')
    text(100+210*b,447,['0 lượt đọc','Tối đa 1 lượt','Tối đa 2 lượt'][b],15,c)
print(f'<circle cx="{X(54/96)}" cy="388" r="6"/><circle cx="{X(22/96)}" cy="388" r="6"/>')
text(95,98,'Rủi ro chọn lọc')
text(169,372,'22/96')
text(391,372,'54/96')
text(625,431,'Độ bao phủ')
print('</svg>')
