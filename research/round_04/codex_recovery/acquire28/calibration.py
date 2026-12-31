from kube import Lab,json,Path
lab=Lab('ev28-cal')
out=Path('calibration.json')
assert not out.exists()
try:
    lab.setup(175,500)
    before=lab.state()
    for q in ('config','quota',(0,),(1,),(0,1),(0,0,1)):
        print(q,lab.obs(q,(None,250)))
    assert before==lab.state()
    print(lab.pod('blocked',[None],'missing',False))
finally:
    out.open('x').write(json.dumps(lab.trace))
