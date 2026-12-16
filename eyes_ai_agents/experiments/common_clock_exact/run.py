import gzip,hashlib,itertools,json
from pathlib import Path
from search import search
P=Path(__file__).resolve().parent;sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(name,r):
    path=P/(name+'.json.gz');assert not path.exists()
    with gzip.GzipFile(filename=str(path),mode='wb',mtime=0) as f:f.write((json.dumps(r,separators=(',',':'))+'\n').encode())
    return {'path':path.name,'sha256':sha(path)}
def main():
    src=json.loads((P/'inputs.json').read_text());assert src['search_sha256']==sha(P/'search.py') and src['protocol_sha256']==sha(P/'PROTOCOL.md');tiny=[]
    for j,c in enumerate(src['tiny']):
        r=search(c['rows'],c['n'],c['cap'],src['limits']);possible=[]
        for q in itertools.permutations(range(c['n'])):
            S={(q[v]-t)%c['n'] for row in c['rows'] for t,v in enumerate(row)}
            if len(S)<=c['cap']:possible.append(q)
        assert r['status']!='UNKNOWN' and (r['status']=='SAT')==bool(possible);tiny.append({'oracle_count':len(possible),'result':r})
    pf={'inputs_sha256':sha(P/'inputs.json'),'cases':tiny,'producer_sha256':sha(Path(__file__))};(P/'preflight.json').write_text(json.dumps(pf,indent=2)+'\n');print(json.dumps({'preflight':'PASS','cases':32}),flush=True);records=[]
    for case in src['datasets']:
        name=case['name'];rows=[row[:2*len(row)//3] for row in case['rows']];assert sum(map(len,rows))==688;print(json.dumps({'case_start':name}),flush=True);r=search(rows,83,37,src['limits']);r.update({'case':name,'prefixes':rows,'inputs_sha256':sha(P/'inputs.json'),'search_sha256':sha(P/'search.py'),'producer_sha256':sha(Path(__file__))});artifact=save(name,r);records.append({'name':name,'status':r['status'],'tests':r['tests'],'states':r['states'],'closed_nodes':len(r['nodes']),'seconds':r['seconds'],'limit':r.get('limit'),'artifact':artifact});print(json.dumps(records[-1]),flush=True)
    out={'records':records,'inputs_sha256':sha(P/'inputs.json'),'preflight_sha256':sha(P/'preflight.json'),'search_sha256':sha(P/'search.py'),'producer_sha256':sha(Path(__file__))};(P/'report.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
