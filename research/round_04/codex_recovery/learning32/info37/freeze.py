from shape import *
X,_=prepare()
V,c=bank(X)
F=features(V)
p=fitshape(V,F[:,1:],X)
Path('info37/model.json').open('x').write(json.dumps([V.tolist(),p.tolist(),norm(np.exp(F.sum(1))).tolist()]))
