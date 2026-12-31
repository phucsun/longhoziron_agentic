"""Live transport check in an otherwise unused namespace, no model."""
import os, json, tempfile, uuid, subprocess as sp
from pathlib import Path
import pilot46 as p
from stratus.tools.kubectl.kubectl import KubeCtl
from stratus.tools.mitigation.rollback_tool import RollbackTool
from stratus.utils import _cleanup_kubernetes_yaml
assert sp.check_output(['kubectl','config','current-context'],text=True).strip()=='kind-stratus45-a'
p.ns='route46-'+uuid.uuid4().hex[:8]
sp.run(['kubectl','create','ns',p.ns],check=True)
sp.run(['kubectl','-n',p.ns,'create','service','clusterip','user-service','--tcp=9090:9999'],check=True)
p.setup()
cmd="kubectl patch service user-service -n "+p.ns+" --type=merge -p='{"+'"spec":{"ports":[{"port":9090,"targetPort":19090}]}}'+"'"
get='kubectl get svc user-service -n '+p.ns+' -o json'
with tempfile.TemporaryDirectory() as out:
    os.environ.update(PILOT_OUTPUT=out,PILOT_SCENARIO='aba')
    before=KubeCtl.exec_command_result(get)
    print(KubeCtl.dry_run_json_output(cmd).status)
    assert KubeCtl.exec_command(cmd).returncode==0
    p.intervene()
    assert len((Path(out)/'external.jsonl').read_text().splitlines())==2
    print((Path(out)/'external.jsonl').read_text())
    assert json.loads(KubeCtl.exec_command_result(get))['spec']['ports'][0]['targetPort']==19090
    f=Path(out)/'old.yaml'
    f.write_text(_cleanup_kubernetes_yaml(before))
    RollbackTool.model_construct()._restore_cluster_state(str(f))
    assert json.loads(KubeCtl.exec_command_result(get))['spec']['ports'][0]['targetPort']==9999
    print('role split, ABA, original apply OK')
