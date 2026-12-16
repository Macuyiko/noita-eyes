import hashlib
import itertools
import json
import re
from pathlib import Path
from oracle import encrypt,physical_model,parse_model,scan_cnf

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def location_decode(rows,key,p,k,s):
    words=[];d=(k-s)%p
    for row in rows:
        pos=[key.index(c)for c in range(p)];word=[]
        for card in row:
            h=pos[card]
            if h>=k:return None
            word.append(h);partner=(h+d)%p
            pos=[(h+k)%p if c==card else((h+s)%p if x==partner else(x+s)%p)for c,x in enumerate(pos)]
            assert sorted(pos)==list(range(p))
        words.append(word)
    return words

def check_live(schema):
    needed=[set()for _ in schema['states']]
    for row,path in zip(schema['rows'],schema['paths']):
        for i,e in enumerate(path):
            parent,card,child=schema['edges'][e];assert card==row[i]
            needed[child].update(row[i+1:])
    assert {c for c,_ in schema['states'][0]}==set(range(schema['parameter'][0]))
    for node,state in enumerate(schema['states'][1:],1):assert {c for c,_ in state}==needed[node]

def native_check(native):
    c=native['container'];assert not c['State']['Running']
    assert c['Image']=='sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06'
    assert c['HostConfig']['Memory']==32*2**30 and c['HostConfig']['NanoCpus']==16*10**9
    mounts=c['Mounts'];assert len(mounts)==1 and mounts[0]['Destination']=='/input'and not mounts[0]['RW']
    assert sha(HERE/(native['tag']+'.log'))==native['log_sha256']

def main():
    result=json.loads((HERE/'result.json').read_bytes());assert not result['actual_fit']
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'and pre['arithmetic_cases']==7813
    for path,value in pre['hashes'].items():assert sha(ROOT/path)==value,path
    checks=0
    for case in pre['cases']:
        feasible=[];p=case['p'];k=case['k']
        for key in itertools.permutations(range(p)):
            for s in range(p):
                checks+=1
                if location_decode(case['rows'],key,p,k,s)is not None:feasible.append([list(key),s])
        assert sorted(feasible)==sorted(case['feasible'])
        tag=case['tag'];schema=json.loads((HERE/(tag+'_schema.json')).read_bytes());check_live(schema)
        assert sha(HERE/(tag+'.cnf'))==case['cnf_sha256']==schema['cnf_sha256']
        if case['key']is not None:
            truth=(HERE/(tag+'_known.bin')).read_bytes();scan_cnf(HERE/(tag+'.cnf'),truth);physical_model(schema,truth)
    assert checks==pre['root_shift_checks']==36480
    nativepre=json.loads((HERE/'native_preflight.json').read_bytes())
    for n,case in zip(nativepre,pre['cases']):
        native_check(n);assert n['status']==('SATISFIABLE'if case['feasible']else'UNSATISFIABLE')
        if case['feasible']:
            schema=json.loads((HERE/(n['tag']+'_schema.json')).read_bytes());truth=parse_model(HERE/(n['tag']+'.log'),schema['variables'])
            scan_cnf(HERE/(n['tag']+'.cnf'),truth);physical_model(schema,truth)
    controls=json.loads((HERE/'controls.json').read_bytes());original=json.loads((ROOT/'experiments/naugam_slot_channels/controls.json').read_bytes())
    for i,source in enumerate(controls):
        assert source['key']==original[i]['key']and source['words']==original[i]['words']and source['shift']==(2,5)[i]
        assert encrypt(source['words'],source['key'],(29,(14-source['shift'])%29,source['shift'],14))==source['full']
        assert source['train']==[row[:87]for row in source['full']]
    cases=[]
    for i,native in enumerate(result['outcomes']):
        source=controls[i];tag=native['tag'];native_check(native)
        schema=json.loads((HERE/(tag+'_schema.json')).read_bytes());assert schema['rows']==source['train']and schema['parameter']==[29,14];check_live(schema)
        assert sha(HERE/(tag+'.cnf'))==schema['cnf_sha256']==sha(HERE/'inputs'/(tag+'.cnf'))
        known=(HERE/(tag+'_known.bin')).read_bytes();scan_cnf(HERE/(tag+'.cnf'),known);physical=physical_model(schema,known)
        assert physical['key']==source['key']and physical['shift']==source['shift']
        assert physical['inputs']==[w[:87]for w in source['words']]
        log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text());assert 'All solvers are fully initialized and launched'in log
        counters=re.findall(r'c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|',log)
        assert sorted(int(x[0])for x in counters)==list(range(16))
        report=dict(tag=tag,status=native['status'],variables=schema['variables'],clauses=schema['clauses'],known_states=physical['states_checked'],
            worker_totals=dict(zip(['conflicts','propagations','restarts','decisions'],[sum(int(x[j])for x in counters)for j in range(1,5)])),
            native_seconds=re.findall(r'Resolution time:\s*([\d.]+) s',log),launch_seconds=re.findall(r'c\[([\d.]+)\] All solvers are fully initialized and launched',log))
        if native['status']=='SATISFIABLE':
            truth=parse_model(HERE/(tag+'.log'),schema['variables']);scan_cnf(HERE/(tag+'.cnf'),truth);fitted=physical_model(schema,truth)
            assert fitted['inputs']==location_decode(schema['rows'],fitted['key'],29,14,fitted['shift'])
            predicted=encrypt(source['words'],fitted['key'],(29,fitted['distance'],fitted['shift'],14))
            reserve=sum(a==b for r,v in zip(predicted,source['full'])for a,b in zip(r[87:],v[87:]))
            assert reserve==native['reserve_matches']
            assert native['key_equal']==(fitted['key']==source['key'])and native['shift_equal']==(fitted['shift']==source['shift'])
            assert native['training_heads_equal']==(fitted['inputs']==[w[:87]for w in source['words']])
            report.update(key_equal=native['key_equal'],shift_equal=native['shift_equal'],reserve=reserve)
        cases.append(report)
    audit=dict(status='PASS',root_shift_cases=checks,arithmetic_preflight=7813,cases=cases,actual_fit=False,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'check.py',HERE/'result.json',HERE/'preflight.json',HERE/'native_preflight.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
