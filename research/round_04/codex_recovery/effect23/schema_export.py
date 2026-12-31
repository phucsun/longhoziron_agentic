"""Offline projection of list identities from a public-format OpenAPI v2 document."""
import json,sys
d=json.load(open(sys.argv[1]))['definitions']
summary={}
def walk(node,path,seen):
    if '$ref' in node:
        name=node['$ref'].split('/')[-1]
        if name not in seen:walk(d[name],path,seen|{name})
        return
    if node.get('type')=='array':
        if node.get('x-kubernetes-list-type')=='map':
            summary['/'.join(path)]=node['x-kubernetes-list-map-keys']
        walk(node['items'],path+['*'],seen)
    for k,v in node.get('properties',{}).items():walk(v,path+[k],seen)
for k in ['io.k8s.api.core.v1.Service','io.k8s.api.apps.v1.Deployment']:
    walk(d[k]['properties']['spec'],[k.split('.')[-1]],set())
sys.stdout.write(json.dumps(summary,indent=2,sort_keys=True))
