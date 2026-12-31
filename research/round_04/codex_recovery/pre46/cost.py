"""Run with the public o200k_base.tiktoken on stdin. No network or API access."""
import sys, tiktoken_ext.openai_public as encodings, tiktoken, hashlib, base64, json
from pathlib import Path

raw = sys.stdin.buffer.read()
assert hashlib.sha256(raw).hexdigest() == "446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d"
encodings.load_tiktoken_bpe = lambda *a, **kw: {
    base64.b64decode(k): int(v) for k, v in (line.split() for line in raw.splitlines())
}
enc = tiktoken.Encoding(**encodings.o200k_base())
stages = "rollback diagnosis diagnosis mitigation NL2Kubectl mitigation reflection rollback rollback diagnosis diagnosis mitigation NL2Kubectl mitigation".split()
def count(text):
    return len(enc.encode_ordinary(text))
def cost(ip, op):
    return (ip + 4 * op) / 2500000

pair = []
for i, method in [('b', 'Original'), ('a', 'Ours')]:
    filename = Path(f'/tmp/lhai45/{i}/try2/llm_requests.jsonl')
    requests = list(map(json.loads, filename.read_text().splitlines()))
    print(method, hashlib.sha256(filename.read_bytes()).hexdigest())
    for j, (x, stage) in enumerate(zip(requests, stages, strict=True), 1):
        assert x['model'] == 'mock/no-network' and not x['input']['extra']
        ip = 3 + sum(3 + sum(count(v) for v in m.values()) for m in x['input']['messages'])
        op = count(x['output'])
        print(j, stage, ip, op, cost(ip,op), cost(ip,2048))
        pair.append((ip,op))
    for group in [*dict.fromkeys(stages), 'total']:
        group_rows = [(n, m) for (n, m), s in zip(pair[-14:],stages) if s == group or group == 'total']
        n, m = map(sum,zip(*group_rows))
        print(group, n, m, cost(n,m), cost(n,len(group_rows)*2048))
n,m = map(sum,zip(*pair))
for k in [1,3,4,5,6,13,16]:
    print(k,'pair(s)', k*n, k*m, cost(k*n,k*m), cost(k*n,k*28*2048))
