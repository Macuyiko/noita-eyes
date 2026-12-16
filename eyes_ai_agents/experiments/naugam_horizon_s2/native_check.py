import json,re
from encode import HERE,ROOT,sha
from oracle import physical_model,scan_cnf,parse_model
from prior_check import stationary

def native(rec):
    tag=rec['tag'];c=rec['container'];state=c['State'];host=c['HostConfig']
    assert not state['Running']and not state['OOMKilled']and not rec['external_stop']
    assert host['NanoCpus']==12*10**9 and host['Memory']==24*2**30
    assert c['Image']=='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'
    assert len(c['Mounts'])==1 and c['Mounts'][0]['Destination']=='/input'and not c['Mounts'][0]['RW']
    assert all(p.suffix=='.cnf'for p in(HERE/'inputs').iterdir())
    for arg in ['-c=16','-solver=k','-shr-strat=1','-gshr-strat=-1']:assert arg in rec['args']
    if tag in ['actual','control']:assert '-t=600'in rec['args']
    assert sha(HERE/(tag+'.log'))==rec['log_sha256']
    z=json.loads((HERE/(tag+'_schema.json')).read_bytes());assert sha(HERE/(tag+'.cnf'))==sha(HERE/'inputs'/(tag+'.cnf'))==z['cnf_sha256']
    log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text());assert re.findall(r'^s\s+(SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$',log,re.M)[-1]==rec['status']
    physical=None
    if rec['status']=='SATISFIABLE':
        t=parse_model(HERE/(tag+'.log'),z['variables']);scan_cnf(HERE/(tag+'.cnf'),t);physical=physical_model(z,t)
        assert stationary(z['rows'],physical['key'],z['parameter'])==physical['inputs']and t==(HERE/(tag+'_returned.bin')).read_bytes()
        assert physical==rec['validation']['physical']
    stats=re.findall(r'^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)',log,re.M)
    if tag in ['actual','control']:assert sorted(int(r[0])for r in stats)==list(range(16))and all(int(r[1])>0 for r in stats)
    return dict(tag=tag,status=rec['status'],native_seconds=float(re.search(r'Resolution time:\s*([\d.]+)',log)[1]),workers_with_conflicts=sum(int(r[1])>0 for r in stats)),physical

