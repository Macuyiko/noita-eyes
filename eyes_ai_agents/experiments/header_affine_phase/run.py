import gzip,hashlib,itertools,json,time
from pathlib import Path
from search import search
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,r):
    path=P/(name+'.json.gz');assert not path.exists()
    with gzip.GzipFile(filename=str(path),mode='wb',mtime=0) as f:f.write((json.dumps(r,separators=(',',':'))+'\n').encode())
    return {'path':path.name,'sha256':sha(path)}
def main():
    src=json.loads((P/'inputs.json').read_text());assert src['search_sha256']==sha(P/'search.py');tiny=[]
    for c in src['tiny']:
        r=search(c['rows'],c['n'],c['cap'],src['limits'],c['offsets']);possible=0
        for q in itertools.permutations(range(c['n'])):possible+=len({(q[v]-t-c['offsets'][m])%c['n'] for m,row in enumerate(c['rows']) for t,v in enumerate(row)})<=c['cap']
        assert r['status']!='UNKNOWN' and (r['status']=='SAT')==bool(possible)
        if c.get('adversarial'):assert any(x['kind']=='branch' for x in r['nodes'])
        tiny.append({'oracle_count':possible,'result':r})
    (P/'preflight.json').write_text(json.dumps({'cases':tiny,'inputs_sha256':sha(P/'inputs.json'),'producer_sha256':sha(Path(__file__))},indent=2)+'\n');print(json.dumps({'preflight':'PASS','cases':33}),flush=True);records=[];started=time.perf_counter()
    def case(name,fullrows,k):
        rows=[row[1:2*len(row)//3] for row in fullrows];headers=[row[0] for row in fullrows];offsets=[k*(h-headers[0])%83 for h in headers];assert sum(map(len,rows))==679;r=search(rows,83,37,src['limits'],offsets);r.update({'case':name,'coefficient':k,'offsets':offsets,'body_prefixes':rows,'inputs_sha256':sha(P/'inputs.json'),'search_sha256':src['search_sha256'],'producer_sha256':sha(Path(__file__))});artifact=save(name,r);rec={'name':name,'coefficient':k,'status':r['status'],'tests':r['tests'],'states':r['states'],'closed_nodes':len(r['nodes']),'seconds':r['seconds'],'limit':r.get('limit'),'artifact':artifact};records.append(rec);return rec
    for j,p in enumerate(src['positives']):print(json.dumps(case('plant'+str(j),p['rows'],p['coefficient'])),flush=True)
    totalnodes=0;completed=[];stop=None
    for k in range(1,83):
        batch=[]
        for d in src['datasets']:
            rec=case(d['name']+'_k'+str(k),d['rows'],k);totalnodes+=rec['closed_nodes'];batch.append({'dataset':d['name'],'status':rec['status'],'nodes':rec['closed_nodes']})
        completed.append(k);print(json.dumps({'coefficient_complete':k,'results':batch,'total_closed_nodes':totalnodes,'elapsed_seconds':time.perf_counter()-started}),flush=True)
        if totalnodes>=src['global_closed_nodes_safety'] and k<82:stop='GLOBAL_CLOSED_NODE_SAFETY';break
    out={'records':records,'completed_coefficients':completed,'unrun_coefficients':list(range(len(completed)+1,83)),'global_closed_nodes':totalnodes,'stop':stop,'inputs_sha256':sha(P/'inputs.json'),'preflight_sha256':sha(P/'preflight.json'),'producer_sha256':sha(Path(__file__))};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
