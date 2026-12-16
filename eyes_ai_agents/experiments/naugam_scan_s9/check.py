import hashlib
import itertools
import json
import re
from pathlib import Path
from oracle import encrypt,literal_decode,parse_model,physical_model,scan_cnf

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def stationary(rows,key,param):
    p,d,s,k=param;words=[]
    for row in rows:
        slots=list(key);positions=[slots.index(c)for c in range(p)];word=[];clock=0
        for c in row:
            x=positions[c];h=(x+clock)%p
            if h>=k:return None
            word.append(h);y=(x+d)%p;other=slots[y]
            slots[x],slots[y]=other,c;positions[c],positions[other]=y,x;clock=(clock+s)%p
        words.append(word)
    return words

def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    prior=ROOT/'experiments/naugam_eyes_included'
    for name in ('encode.py','oracle.py'):assert sha(HERE/name)==sha(prior/name)
    original=json.loads((ROOT/'experiments/naugam_two_card_tree/sources.json').read_bytes())[1]
    source=json.loads((HERE/'source_original.json').read_bytes());assert source==original and source['seed']==827000
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    manifest=json.loads((HERE/'manifest.json').read_bytes());assert manifest['batch']==[dict(d=32,s=9)]
    for path,value in manifest['hashes'].items():assert sha(ROOT/path)==value,path
    old=json.loads((ROOT/'experiments/naugam_offsets/reset_result.json').read_bytes())
    expected=sorted([dict(d=r['d'],s=r['s'])for r in old['results']['raw0_gap0']if r['status']=='open'and r['k']==41 and(r['d']+r['s'])%83==41],key=lambda r:r['s'])
    previous=json.loads((ROOT/'experiments/naugam_fixed_origin_s7/coverage.json').read_bytes())
    done={row['parameter']['s']for row in previous['included_cases']if row['actual_status']!='UNRUN'}
    assert done=={1,2,3,4,5,6,7,8,11}
    assert manifest['candidates']==expected and manifest['remaining_order']==previous['remaining_order']==[r for r in expected if r['s']not in done]
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    rootchecks=0
    for case in pre['cases']:
        valid=[]
        for key in itertools.permutations(range(5)):
            rootchecks+=1
            if literal_decode(case['rows'],key,case['parameter'])is not None:valid.append(list(key))
        assert sorted(valid)==sorted(case['valid_keys'])
    assert rootchecks==pre['root_checks']==1200
    controls=json.loads((HERE/'control_rows.json').read_bytes());known=[]
    for param in manifest['batch']:
        d,s=param['d'],param['s'];rows=encrypt(source['inputs'],source['key'],(83,d,s,41))
        assert rows==controls[str(s)]and list(map(len,rows))==list(map(len,actual))
        assert set(c for row in rows for c in row)==set(range(83))and not any(a==b for row in rows for a,b in zip(row,row[1:]))
        tag=f's{s}_control';schema=json.loads((HERE/(tag+'_schema.json')).read_bytes());truth=(HERE/(tag+'_known.bin')).read_bytes()
        assert schema['rows']==rows and schema['parameter']==[83,d,s,41]
        scan_cnf(HERE/(tag+'.cnf'),truth);physical=physical_model(schema,truth)
        assert physical['key']==source['key']and physical['inputs']==source['inputs']
        assert stationary(rows,source['key'],schema['parameter'])==source['inputs']
        actual_schema=json.loads((HERE/(f's{s}_actual_schema.json')).read_bytes());assert actual_schema['rows']==actual and actual_schema['paths']==schema['paths']
        known.append(dict(s=s,clauses=schema['clauses'],states=physical['states_checked']))
    reports=[]
    for row in result['outcomes']:
        native=row['native'];tag=native['tag'];kind=row['kind'];param=row['parameter'];d,s=param['d'],param['s']
        c=native['container'];assert c['Image']==result['image']and not c['State']['Running']
        assert c['HostConfig']['NanoCpus']==12*10**9 and c['HostConfig']['Memory']==24*2**30
        mounts=c['Mounts'];assert len(mounts)==1 and mounts[0]['Destination']=='/input'and not mounts[0]['RW']
        assert all(p.suffix=='.cnf'for p in(HERE/'inputs').iterdir())
        schema=json.loads((HERE/(tag+'_schema.json')).read_bytes());assert schema['rows']==(actual if kind=='actual'else controls[str(s)])
        assert schema['parameter']==[83,d,s,41]and sha(HERE/(tag+'.cnf'))==schema['cnf_sha256']==sha(HERE/'inputs'/(tag+'.cnf'))
        assert len(schema['states'])==1037 and sum(map(len,schema['rows']))==1036
        assert all(len(heads)==41 for heads in schema['heads'])
        assert sha(HERE/(tag+'.log'))==native['log_sha256']
        log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text())
        assert 'All solvers are fully initialized and launched'in log and 'Producers: 16, Consumers: 16'in log
        counters=re.findall(r'c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|',log)
        report=dict(tag=tag,status=native['status'],kind=kind,parameter=param,external_stop=native['external_stop'],oom=c['State']['OOMKilled'],
            native_seconds=re.findall(r'Resolution time:\s*([\d.]+) s',log),launch_seconds=re.findall(r'c\[([\d.]+)\] All solvers are fully initialized and launched',log))
        if counters:
            assert sorted(int(x[0])for x in counters)==list(range(16))
            assert all(int(x[1])>0 and int(x[2])>0 for x in counters)
            report['worker_totals']=dict(zip(['conflicts','propagations','restarts','decisions'],[sum(int(x[j])for x in counters)for j in range(1,5)]))
        if native['status']=='SATISFIABLE':
            truth=parse_model(HERE/(tag+'.log'),schema['variables']);scan_cnf(HERE/(tag+'.cnf'),truth);physical=physical_model(schema,truth)
            assert physical==native['validation']['physical'];report['states_checked']=physical['states_checked']
            assert stationary(schema['rows'],physical['key'],schema['parameter'])==physical['inputs']
            if kind=='control':
                assert native['key_equal']==(physical['key']==source['key'])
                assert native['input_matches']==sum(a==b for x,y in zip(physical['inputs'],source['inputs'])for a,b in zip(x,y))
                report.update(key_equal=native['key_equal'],input_matches=native['input_matches'])
        if kind=='control':assert native['status']!='UNSATISFIABLE'
        reports.append(report)
    pairs={r['parameter']['s']for r in reports}
    assert all(sum(r['parameter']['s']==s for r in reports)==2 for s in pairs)
    assert len(pairs)==1
    audit=dict(status='PASS',tiny_roots=rootchecks,known_certificates=known,cases=reports,actual_cells=1036,historical_solution=False,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'check.py',HERE/'result.json',HERE/'manifest.json',HERE/'preflight.json']})
    path=HERE/'audit.json'
    if path.exists():assert json.loads(path.read_bytes())==audit
    else:path.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(dict(status='PASS',cases=reports)))

if __name__=='__main__':main()
