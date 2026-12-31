import json,sys
sys.path.insert(0,'../musique')
from ext import show
D=json.load(open('../musique/rest.json'))[40:48];t=int(sys.argv[1])
for n,r in enumerate(D):
    print(f'\n######## CÂU {n+1}\n{show(r["steps"])}')
    for i in range(5*t-5,5*t): print(f'[{i}] {r["P"][i]}')
