"""Chương trình THẬT viết gọn theo hạt (ORACLE chẩn đoán): chỉ gồm luật đang bật. that.code(seed)"""
import sys,os
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import exec15 as M
def ts(seed):
    P=M.rules(seed)[0];return {n:c.cell_contents for f in(P['shop'],P['repricer'],P['reorder']) for n,c in zip(f.__code__.co_freevars,f.__closure__) if not callable(c.cell_contents)}
def code(seed):
    t=ts(seed);S,R,O=t['S'],t['R'],t['O'];L=['def shop(state,event):','    i=event["input"];it=state["item"][i["item"]];q=i["qty"];status="ok";total=0']
    k='if'
    for n,c,u in(('inactive','not it["active"]','inactive'),('limit',f'q>={t["M"]}','limit'),('het','it["stock"]<q','backorder')):
        if n in S:L.append(f'    {k} {c}:status="{u}"');k='elif'
    L+=['    if status=="ok":','        total=it["price"]*q',f'        if q>={t["T"]}:total=total*{100-t["pc"]}//100']
    if 'phi' in S:L.append(f'        if total<{t["FT"]}:total+={t["FE"]}')
    L+=['    o=i["order"];w=[["ord",o,"item",i["item"]],["ord",o,"qty",q],["ord",o,"total",total],["ord",o,"status",status]]','    if status=="ok":w.append(["item",i["item"],"stock",it["stock"]-q])','    return w','def repricer(state,event):','    w=[]','    for k,x in state["item"].items():','        if x["active"]:','            p=x["cost"]*(100+state["cat"][x["cat"]]["margin"])//100']
    if 'xa' in R:L.append(f'            if x["stock"]>{t["CL"]}:p=p*{100-t["cp"]}//100')
    if 'san' in R:L.append(f'            p=max(p,x["cost"]+{t["K"]})')
    L+=['            if p!=x["price"]:w.append(["item",k,"price",p])','    return w','def reorder(state,event):','    w=[]','    for k,x in state["item"].items():','        rp=state["cat"][x["cat"]]["reorder_point"]',f'        if x["active"] and x["stock"]<rp'+(f' and x["cost"]<={t["cx"]}' if O=='dat' else '')+':','            q=2*rp-x["stock"]']
    if O!='dat':L[-1]=f'            q=max(2*rp-x["stock"],{t["lo"]})' if O=='lo' else f'            q=min(2*rp-x["stock"],{t["cap"]})'
    L+=['            n=f"P{event[\'id\']}-{k}"','            w+=[["po",n,"item",k],["po",n,"qty",q],["item",k,"stock",x["stock"]+q]]','    return w'];return '\n'.join(L)
