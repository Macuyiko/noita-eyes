import hashlib
import itertools as it
import json
import re
import time
from pathlib import Path
from oracle import physical_model,scan_cnf,parse_model,encrypt

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def stationary(rows,key,param):
    p,d,s,k=param
    for row in rows:
        slots=list(key); loc=[slots.index(c)for c in range(p)]; clock=0
        for c in row:
            x=loc[c]; head=(x+clock)%p
            if head>=k:return False
            y=(x+d)%p; other=slots[y]; slots[x],slots[y]=slots[y],slots[x]; loc[c],loc[other]=y,x; clock=(clock+s)%p
    return True

def main():
    started=time.monotonic(); result=json.loads((HERE/'result.json').read_bytes()); validated=ROOT/'experiments/naugam_slot_channels'; pre=json.loads((validated/'preflight.json').read_bytes())
    assert sha(HERE/'encode.py')==sha(validated/'encode.py')
    assert sha(HERE/'oracle.py')==sha(validated/'oracle.py')
    for report in [result,pre]:
        for path,value in report['hashes'].items():assert sha(ROOT/path)==value,path
    comparison=json.loads((validated/'comparison.json').read_bytes()); assert comparison['status']=='PASS'
    for path,value in comparison['hashes'].items():assert sha(ROOT/path)==value
    assert all(r['base_exactly_unchanged']for r in comparison['cases'])
    roots=0; known_clauses=0
    for case in pre['cases']:
        fixture=case['fixture']; p=fixture['parameter'][0]; valid=[]
        for key in it.permutations(range(p)):
            roots+=1
            if stationary(fixture['rows'],key,fixture['parameter']):valid.append(list(key))
        assert valid==case['valid_keys']
        tag='tiny'+str(case['case']); schema=json.loads((HERE/(tag+'_schema.json')).read_bytes())
        assert sha(HERE/(tag+'.cnf'))==schema['cnf_sha256']==case['cnf_sha256']
        if valid:
            truth=(validated/(tag+'_known.bin')).read_bytes(); known_clauses+=scan_cnf(HERE/(tag+'.cnf'),truth)['clauses_checked']
            physical=physical_model(schema,truth); assert physical['key']==fixture['key'] and physical['inputs']==fixture['inputs']
    assert roots==pre['root_checks']==5280 and pre['local_gate_truth_checks']==24 and pre['exactly_one_assignments']==62
    nativepre=json.loads((HERE/'native_preflight.json').read_bytes()); native_states=[]
    for native,case in zip(nativepre,pre['cases']):
        assert not native['container']['State']['Running'] and not native['container']['State']['OOMKilled']
        assert native['status']==('SATISFIABLE'if case['valid_keys']else'UNSATISFIABLE')
        if case['valid_keys']:
            tag=native['tag']; schema=json.loads((HERE/(tag+'_schema.json')).read_bytes()); assignment=parse_model(HERE/(tag+'.log'),schema['variables'])
            scan_cnf(HERE/(tag+'.cnf'),assignment); physical_model(schema,assignment)
        native_states.append(native['status'])
    sources=json.loads((HERE/'controls.json').read_bytes()); assert sha(HERE/'controls.json')==sha(ROOT/'experiments/naugam_binary_flow83/controls.json')
    reports=[]
    for i,native in enumerate(result['outcomes']):
        tag=native['tag']; src=sources[i]; schema=json.loads((HERE/(tag+'_schema.json')).read_bytes()); known=json.loads((HERE/(tag+'_known.json')).read_bytes())
        assert schema['rows']==src['train'] and schema['parameter']==[83,33,8,41]
        assert sum(map(len,src['train']))==817
        assert sum(len(r)-n for r,n in zip(src['rows'],src['cuts']))==210
        assert sha(HERE/(tag+'.cnf'))==schema['cnf_sha256']==known['cnf_sha256']==sha(HERE/'inputs'/(tag+'.cnf'))
        value=(HERE/(tag+'_known.bin')).read_bytes(); assert sha(HERE/(tag+'_known.bin'))==known['known_sha256']
        certificate=scan_cnf(HERE/(tag+'.cnf'),value); physical=physical_model(schema,value)
        assert physical['key']==src['key'] and physical['inputs']==[w[:n]for w,n in zip(src['inputs'],src['cuts'])]
        assert encrypt(src['inputs'],src['key'],schema['parameter'])==src['rows']
        container=native['container']; assert container['Image']==result['image'] and not container['State']['Running']
        assert container['HostConfig']['Memory']==32*2**30 and container['HostConfig']['NanoCpus']==16*10**9
        mounts=container['Mounts']; assert len(mounts)==1 and mounts[0]['Destination']=='/input' and not mounts[0]['RW']
        assert all(p.suffix=='.cnf'for p in (HERE/'inputs').iterdir())
        log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text())
        assert 'All solvers are fully initialized and launched'in log and 'Producers: 16, Consumers: 16'in log
        report=dict(tag=tag,variables=schema['variables'],clauses=schema['clauses'],known_certificate=certificate,
                    states_checked=physical['states_checked'],native_status=native['status'],container_terminal=True,oom=container['State']['OOMKilled'])
        counters=re.findall(r'c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|',log)
        if counters:
            assert sorted(int(r[0])for r in counters)==list(range(16))
            report['worker_totals']=dict(zip(['conflicts','propagations','restarts','decisions'],[sum(int(r[j])for r in counters)for j in range(1,5)]))
        report['native_resolution_seconds']=re.findall(r'Resolution time:\s*([\d.]+) s',log)
        report['launch_seconds']=re.findall(r'c\[([\d.]+)\] All solvers are fully initialized and launched',log)
        if native['status']=='SATISFIABLE':
            truth=parse_model(HERE/(tag+'.log'),schema['variables']); scan_cnf(HERE/(tag+'.cnf'),truth); fitted=physical_model(schema,truth)
            predicted=encrypt(src['inputs'],fitted['key'],schema['parameter']); matches=sum(a==b for r,s,n in zip(predicted,src['rows'],src['cuts'])for a,b in zip(r[n:],s[n:]))
            assert matches==native['reserve_matches'] and native['key_equal']==(fitted['key']==src['key'])
            assert native['training_heads_equal']==(fitted['inputs']==[w[:n]for w,n in zip(src['inputs'],src['cuts'])])
            report.update(key_equal=native['key_equal'],reserve=matches)
        else:assert native['reserve_matches']is None and not native['key_equal']
        reports.append(report)
    audit=dict(status='PASS',root_permutations_checked=roots,known_tiny_clauses=known_clauses,native_tiny=native_states,cases=reports,
        reused_validated29_clause_comparison=comparison['cases'],encoder_unchanged=(sha(HERE/'encode.py')==sha(validated/'encode.py')),seconds=time.monotonic()-started,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'check.py',HERE/'result.json',validated/'preflight.json',HERE/'native_preflight.json',validated/'comparison.json',HERE/'diagnose.py',HERE/'differences.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n'); print(audit,flush=True)

if __name__=='__main__':main()
