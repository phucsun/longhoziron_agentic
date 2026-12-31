"""Ghi cấu hình thực tế của từng thí nghiệm. CHỈ đọc: /api/version, /api/tags, /api/show, /api/ps, params của model, nhật ký. Không gọi sinh văn bản.
python3 make_manifest.py  -> <thí nghiệm>.json + index.json (có dấu thời gian, không ghi đè bản cũ khác nội dung)"""
import hashlib,json,os,platform,re,subprocess,time,urllib.request
H=os.path.dirname(os.path.abspath(__file__));S=H+'/..';U='http://localhost:11434';M='qwen3.5:4b'
def api(p,d=None): return json.load(urllib.request.urlopen(urllib.request.Request(U+p,json.dumps(d).encode() if d else None),timeout=20))
sh=lambda c:subprocess.run(c,shell=True,capture_output=True,text=True).stdout.strip()
sha=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest() if os.path.exists(f) else None
# mặc định của backend, đọc từ api/types.go DefaultOptions v0.40.21
BACK=dict(temperature=.8,top_k=40,top_p=.9,min_p=0.0,typical_p=1.0,repeat_last_n=64,repeat_penalty=1.0,presence_penalty=0.0,frequency_penalty=0.0,seed=-1,num_predict=-1)
IGN={'num_ctx':'chỉ là gợi ý để tính số luồng (mlxrunner/parallel.go:15); runner không cắt ở 8192 hay 16384: nhật ký có prompt dài hơn 8192 được xử lý đủ; theo mã, giới hạn là context của model (nhật ký ghi 262144)','stop':'runner MLX không đọc (chỉ llm/llama_server.go đọc); dừng nhờ token kết thúc của tokenizer (mlxrunner/pipeline.go:342)'}
def merge(model,req):
    out={}
    for k,v in BACK.items(): out[k]=dict(value=v,source='mặc định backend')
    for k,v in model.items(): out[k]=dict(value=v,source='mặc định của model (Modelfile)')
    for k,v in req.items(): out[k]=dict(value=v,source='request') if k not in IGN else dict(value=v,source='request NHƯNG BỊ BỎ QUA',note=IGN[k])
    if out['temperature']['value']==0:
        for k in('top_k','top_p','min_p','seed'): out[k]['note']='không có tác dụng khi temperature 0 (argmax sau khi trừ penalty; sample.go distribution())'
    if out['presence_penalty']['value']: out['presence_penalty']['note']='trừ trên cửa sổ 64 token GẦN NHẤT, tính cả đuôi prompt (scheduler.go:623 nạp request.Tokens); SGLang chỉ tính token đã sinh, không giới hạn cửa sổ'
    return out
base=dict(seed=0,num_ctx=16384,stop=['<|im_end|>'])
R=lambda T=0,**k:dict(base,temperature=T,**k)
X={ # tên: (script, file ra, {vai: options gửi đi})
 'E2':(['parser_pilot/e2.py','parser_pilot/run.py'],'parser_pilot/e2.jsonl',dict(lead=R(num_predict=2048),reader=R(num_predict=512),oneshot=R(num_predict=400))),
 'B1':(['parser_pilot/e2.py','parser_pilot/run.py'],'parser_pilot/e2s.jsonl',dict(lead=R(num_predict=2048),reader=R(num_predict=512),oneshot=R(num_predict=400))),
 'P4':(['arch_pilot/p4_setreader.py','arch_pilot/common.py'],'arch_pilot/p4.json',dict(reader=R(num_predict='512 hoặc 1024'))),
 'micro':(['arch_pilot/micro.py','arch_pilot/common.py'],'arch_pilot/micro.json',dict(all=R(num_predict='theo script'))),
 'P7':(['arch_pilot/p7_long.py','arch_pilot/common.py'],'arch_pilot/p7.jsonl',dict(lead=R(num_predict=2048),reader=R(num_predict=512))),
 'P8':(['arch_pilot/p8_closed.py','arch_pilot/common.py'],'arch_pilot/p8_R5_14k.jsonl',dict(lead=R(num_predict=2048),reader=R(num_predict=512))),
 'sensitivity':(['sensitivity/sens.py'],'sensitivity/cache.jsonl',{c:R(T,presence_penalty=p,num_predict=512,seed=s) for c,T,p,s in(('c0',0,1.5,0),('c1',0,0,0),('c2',.7,0,[1,2,3]),('c3',.7,1.5,[1,2,3]))}|dict(lead_c0=R(num_predict=2048,presence_penalty=1.5),lead_c1_c2=R(num_predict=2048,presence_penalty=0))),
 'P9':(['p9/p9.py'],'p9/p9.json',dict(expand=R(presence_penalty=0,num_predict=300),reader=R(presence_penalty=0,num_predict=512))),
 'X1_cfgx':(['cfgx/cfgx.py'],'cfgx/b.jsonl',dict(cP=R(.7,presence_penalty=0,top_p=1.0,top_k=0,seed=[1,2,3],num_predict=512),c0r=R(presence_penalty=1.5,num_predict=512),c1r=R(presence_penalty=0,num_predict=512),lead=R(presence_penalty=[0,1.5],num_predict=2048))),
 'X2_recov':(['recov/recov.py'],'recov/recov.json',dict(expand=R(presence_penalty=0,num_predict=300),reader=R(presence_penalty=0,num_predict=512)))}
EXTRA={'X2_recov':dict(embedding_model='qwen3-embedding:0.6b',quantization='Q8_0 GGUF',pooling='token cuối (pooling_type 3)',truncate=False)}   # seed dạng danh sách = mỗi seed một lời gọi riêng
PAPER=dict(reader=dict(temperature=0.7,max_tokens=512,stop='unknown/Unknown (dừng ngay tại chuỗi)',top_p='1.0 — nếu server theo mặc định SGLang và thư mục model không có generation_config.json (HuggingFace trả 404 ngày 26/12/2026)',top_k='tắt — cùng điều kiện',presence_penalty='0.0 mặc định giao thức SGLang; không thể đến từ generation_config',context=5120,dtype='bfloat16',thinking=False),lead=dict(temperature=0.0,engine='sglang offline',thinking=True),khong_xac_minh=['bản cục bộ ../Qwen3.5-4B của tác giả có thể khác HuggingFace','đường --grpc-mode của router có thể áp mặc định khác server HTTP','phiên bản SGLang thực chạy khi đo số trong bài'])
def main():
    sm=api('/api/show',{'model':M});tag=next(t for t in api('/api/tags')['models'] if t['name']==M);ps=[{k:p.get(k) for k in('name','digest','context_length','size_vram')} for p in api('/api/ps')['models']]
    mp={}
    for l in (sm.get('parameters') or '').splitlines():
        a=l.split(None,1)
        if len(a)==2: mp[a[0]]=float(a[1]) if re.fullmatch(r'-?[\d.]+',a[1]) else a[1]
    log=os.path.expanduser('~/.ollama/logs/server.log');L=sh(f"tail -n +5994064 '{log}' | grep -a 'cache hit\\|cache miss\\|MLX automatic parallelism'");tot=[int(x) for x in re.findall(r'cache (?:hit|miss)" total=(\d+)',L)]
    run=sh("ps ax -o lstart,command | grep 'ollama runner' | grep -v grep");env=dict(backend='Ollama '+api('/api/version')['version'],runner=sm['details'].get('runner'),runner_process=run,model=M,digest=tag['digest'],quantization=sm['details'].get('quantization_level'),format=sm['details'].get('format'),model_params=mp,train_context=sm['model_info'].get('qwen3_5.context_length'),hardware=dict(chip=sh('sysctl -n machdep.cpu.brand_string'),ram_gb=int(sh('sysctl -n hw.memsize') or 0)//2**30,os=sh('sw_vers -productVersion'),build=sh('sw_vers -buildVersion')),python=platform.python_version(),loaded=ps,observed_in_log=dict(so_yeu_cau=len(tot),prompt_dai_nhat=max(tot,default=0),prompt_tren_8192=sum(t>8192 for t in tot),dong_song_song=(re.findall(r'MLX automatic parallelism".*',L) or [''])[-1][:220]))
    idx={}
    for n,(sc,out,roles) in X.items():
        o=f'{S}/{out}';m=dict(experiment=n,doc_cach_doc='requested = suy từ script; effective_inferred = gộp theo mã nguồn v0.40.21, KHÔNG đọc trực tiếp từ bộ lấy mẫu; env = chụp lúc ghi manifest; paper = đọc từ mã phát hành của tác giả, không phải cấu hình đã quan sát khi đo số trong bài',written=time.strftime('%Y-%m-%dT%H:%M:%S%z'),status=f'có file kết quả, {sum(1 for _ in open(o))} dòng (chưa khẳng định đủ mẫu)' if os.path.exists(o) else 'chưa có file kết quả (cấu hình dự kiến)',output_mtime=time.strftime('%Y-%m-%dT%H:%M:%S',time.localtime(os.path.getmtime(o))) if os.path.exists(o) else None,env=env,scripts={s:sha(f'{S}/{s}') for s in sc},prompt_template='ChatML tự ghép, raw=true: Ollama không áp template; reader/oneshot có khối <think> rỗng (không suy nghĩ), lead mở <think>',extra=EXTRA.get(n),roles={r:dict(requested={k:v for k,v in q.items()},effective_inferred=merge(mp,q)) for r,q in roles.items()},paper=PAPER if n in('E2','B1','sensitivity','P7','P8') else None,
          unverified=['giá trị cuối cùng trong bộ lấy mẫu suy ra từ mã nguồn v0.40.21, chưa đọc trực tiếp từ tiến trình','bản đã cài đúng bằng mã nguồn gắn thẻ cùng số (chưa so mã băm bản dựng)','kết quả temperature 0 có thể đổi theo phần prompt đã cache và cách chia prefill 2048 token'])
        f=f'{H}/{n}.json';new=json.dumps(m,ensure_ascii=False,indent=1)
        if os.path.exists(f):
            old=json.load(open(f));same=lambda a:{k:v for k,v in a.items() if k not in('written','status')}|{'env':{k:v for k,v in a['env'].items() if k!='loaded'}}
            if same(old)!=same(m): os.rename(f,f"{H}/{n}.{old['written'].replace(':','')}.json")
        open(f,'w').write(new);idx[n]=dict(file=n+'.json',status=m['status'],digest=tag['digest'][:12])
    json.dump(idx,open(H+'/index.json','w'),ensure_ascii=False,indent=1);return env,idx
if __name__=='__main__':
    e,i=main();print(json.dumps(e,ensure_ascii=False,indent=1));print(i)
