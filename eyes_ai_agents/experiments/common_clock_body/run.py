import gzip,hashlib,importlib.util,itertools,json
from pathlib import Path
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('exact_rank_union',P.parent/'common_clock_exact/search.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
def save(name,r):
    path=P/(name+'.json.gz');assert not path.exists()
    with gzip.GzipFile(filename=str(path),mode='wb',mtime=0) as f:f.write((json.dumps(r,separators=(',',':'))+'\n').encode())
    return {'path':path.name,'sha256':sha(path)}
def main():
    src=json.loads((P/'inputs.json').read_text());assert src['search_helper_sha256']==sha(P.parent/'common_clock_exact/search.py') and src['protocol_sha256']==sha(P/'PROTOCOL.md');tiny=[]
    for c in src['tiny']:
        r=h.search(c['rows'],c['n'],c['cap'],src['limits']);possible=0
        for q in itertools.permutations(range(c['n'])):possible+=len({(q[v]-t)%c['n'] for row in c['rows'] for t,v in enumerate(row)})<=c['cap']
        assert r['status']!='UNKNOWN' and (r['status']=='SAT')==bool(possible)
        if c.get('adversarial_injective'):assert any(n['kind']=='branch' for n in r['nodes'])
        tiny.append({'oracle_count':possible,'result':r})
    (P/'preflight.json').write_text(json.dumps({'inputs_sha256':sha(P/'inputs.json'),'cases':tiny,'producer_sha256':sha(Path(__file__))},indent=2)+'\n');print(json.dumps({'preflight':'PASS','cases':33,'nontrivial_branch_fixture':True}),flush=True);records=[]
    for case in src['datasets']:
        name=case['name'];rows=[row[1:2*len(row)//3] for row in case['rows']];assert sum(map(len,rows))==679;print(json.dumps({'case_start':name}),flush=True);r=h.search(rows,83,37,src['limits']);r.update({'case':name,'body_prefixes':rows,'coordinates':src['coordinates'],'inputs_sha256':sha(P/'inputs.json'),'search_helper_sha256':src['search_helper_sha256'],'producer_sha256':sha(Path(__file__))});artifact=save(name,r);records.append({'name':name,'status':r['status'],'tests':r['tests'],'states':r['states'],'closed_nodes':len(r['nodes']),'seconds':r['seconds'],'limit':r.get('limit'),'artifact':artifact});print(json.dumps(records[-1]),flush=True)
    (P/'report.json').write_text(json.dumps({'records':records,'inputs_sha256':sha(P/'inputs.json'),'preflight_sha256':sha(P/'preflight.json'),'producer_sha256':sha(Path(__file__))},indent=2)+'\n')
if __name__=='__main__':main()
