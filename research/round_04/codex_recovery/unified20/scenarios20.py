"""Check pinned sparse checkouts without importing their clients or invoking Helm."""
import json,hashlib,subprocess
from pathlib import Path
import yaml

base=Path(__file__).resolve().parents[4]/'.venv-pc17/agent19'
commits={'lab':'576c3f080c7ae2459a972afd4a2f8d5f01828430','itbench':'2f3b6cd9c52cf0a489d5f18915f38daff1b57320'}
files={}
def source(project,path):
    root=base/project
    assert subprocess.check_output(['git','-C',root,'rev-parse','HEAD'],text=True).strip()==commits[project]
    data=(root/path).read_bytes()
    assert data==subprocess.check_output(['git','-C',root,'show','HEAD:'+path])
    files[path]=hashlib.sha256(data).hexdigest()
    return data.decode()

registry=source('lab','aiopslab/orchestrator/problems/registry.py')
kafka=source('lab','aiopslab/orchestrator/problems/kafka_queue_problems/kafka_queue_problems.py')
fault=source('lab','aiopslab/generators/fault/inject_otel.py')
criteria=source('lab','aiopslab/orchestrator/tasks/mitigation.py')
metadata=json.loads(source('lab','aiopslab/service/metadata/astronomy-shop.json'))
checks=['astronomy_shop_kafka_queue_problems-mitigation-1','scale_pod_zero_social_net-mitigation-1',
        'misconfig_app_hotel_res-mitigation-1','k8s_target_port-misconfig-mitigation-1']
for case in checks:
    assert any(line.strip().startswith('"'+case+'":') for line in registry.splitlines()),case
assert 'inject_fault("kafkaQueueProblems")' in kafka and 'wait_until_pods_healthy' in kafka
assert all(token in fault for token in ['flagd-config','demo.flagd.json','defaultVariant','rollout restart deployment flagd'])
assert 'container_status.ready' in criteria
it={}
for case in [58,63]:
    doc=yaml.safe_load(source('itbench',f'library/scenarios/{case}/scenario.yaml'))
    assert doc['environment']['applications'][0]['id']=='opentelemetry-demo'
    event=doc['faults'][0]
    inj,=event['injections']
    target=inj['targets'][0]['kubernetes']
    it[case]=[inj['id'],target['kind'],target['name']]
    if case==63:
        follow,=event['waitFor']['postInjection']
        assert follow['id']=='delete-workload-pods' and follow['workload']['name']=='email'
assert it[58]==['scaled-to-zero-kubernetes-workload','Deployment','accounting']
assert it[63][0]=='corrupted-kubernetes-secret-credentials'
print(json.dumps(dict(revisions=commits,sha256=files,aiopslab=checks,itbench=it,
      chart=metadata['Helm Config'],stage='source check only, no deployed workload or scores'),indent=2))
