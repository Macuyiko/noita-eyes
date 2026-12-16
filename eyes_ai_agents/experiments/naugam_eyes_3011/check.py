"""Independent complete model/physical replay; never starts a solver."""
import hashlib
import json
import re
from pathlib import Path
from oracle import encrypt,parse_model,physical_model,scan_cnf

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    assert [r['tag']for r in result['outcomes']]==['actual','control']
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    previous=ROOT/'experiments/naugam_slot_channels83'
    for name in ('encode.py','oracle.py'):assert sha(HERE/name)==sha(previous/name)
    prior=json.loads((previous/'audit.json').read_bytes());assert prior['status']=='PASS'
    for path,value in prior['hashes'].items():assert sha(ROOT/path)==value,path
    corpus=json.loads((ROOT/'data/corpus.json').read_bytes())
    full=[corpus['full'][n]for n in corpus['names']];assert sum(map(len,full))==1036
    source=json.loads((HERE/'control_source.json').read_bytes())
    original=json.loads((ROOT/'experiments/naugam_binary_flow83/controls.json').read_bytes())[1]
    assert source['key']==original['key'] and source['inputs']==original['inputs']
    assert source['rows']==encrypt(source['inputs'],source['key'],[83,30,11,41])
    rows={'actual':[r[1:]for r in full],'control':source['rows']}
    assert list(map(len,rows['actual']))==list(map(len,rows['control']))
    assert set(c for row in rows['control']for c in row)==set(range(83))
    assert not any(a==b for row in rows['control']for a,b in zip(row,row[1:]))
    actual_schema=json.loads((HERE/'actual_schema.json').read_bytes())
    control_schema=json.loads((HERE/'control_schema.json').read_bytes())
    assert actual_schema['paths']==control_schema['paths']
    cases=[]
    for native in result['outcomes']:
        tag=native['tag'];schema=json.loads((HERE/(tag+'_schema.json')).read_bytes())
        assert schema['parameter']==[83,30,11,41] and schema['rows']==rows[tag]
        assert sum(map(len,schema['rows']))==1027
        assert sha(HERE/(tag+'.cnf'))==schema['cnf_sha256']==sha(HERE/'inputs'/(tag+'.cnf'))
        container=native['container'];state=container['State']
        assert not state['Running'] and container['Image']==result['image']
        assert container['HostConfig']['Memory']==32*2**30 and container['HostConfig']['NanoCpus']==16*10**9
        mounts=container['Mounts'];assert len(mounts)==1 and mounts[0]['Destination']=='/input' and not mounts[0]['RW']
        assert all(p.suffix=='.cnf'for p in (HERE/'inputs').iterdir())
        log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text())
        assert sha(HERE/(tag+'.log'))==native['log_sha256']
        assert 'All solvers are fully initialized and launched'in log and 'Producers: 16, Consumers: 16'in log
        report=dict(tag=tag,status=native['status'],variables=schema['variables'],clauses=schema['clauses'],terminal=True,oom=state['OOMKilled'],external_stop=native['external_stop'])
        counters=re.findall(r'c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|',log)
        if counters:
            assert sorted(int(r[0])for r in counters)==list(range(16))
            report['worker_totals']=dict(zip(['conflicts','propagations','restarts','decisions'],[sum(int(r[j])for r in counters)for j in range(1,5)]))
        report['resolution_seconds']=re.findall(r'Resolution time:\s*([\d.]+) s',log)
        report['launch_seconds']=re.findall(r'c\[([\d.]+)\] All solvers are fully initialized and launched',log)
        if native['status']=='SATISFIABLE':
            truth=parse_model(HERE/(tag+'.log'),schema['variables']);assert truth==(HERE/(tag+'_returned.bin')).read_bytes()
            report['cnf_check']=scan_cnf(HERE/(tag+'.cnf'),truth)
            physical=physical_model(schema,truth)
            assert physical==native['validation']['physical']
            assert encrypt(physical['inputs'],physical['key'],schema['parameter'])==rows[tag]
            report['states_checked']=physical['states_checked']
            if tag=='control':
                assert native['key_equal']==(physical['key']==source['key'])
                assert native['input_matches']==sum(a==b for w,v in zip(source['inputs'],physical['inputs'])for a,b in zip(w,v))
                report.update(key_equal=native['key_equal'],input_matches=native['input_matches'])
        if tag=='control':
            assert native['status']!='UNSATISFIABLE'
            known=(HERE/'control_known.bin').read_bytes();scan_cnf(HERE/'control.cnf',known);physical=physical_model(schema,known)
            assert physical['key']==source['key'] and physical['inputs']==source['inputs']
            report['known_control_certificate']=True
        cases.append(report)
    audit=dict(status='PASS',cases=cases,held_out=0,historical_solution=False,hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'check.py',HERE/'result.json',previous/'audit.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
