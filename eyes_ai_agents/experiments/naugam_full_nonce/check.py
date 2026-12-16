import importlib.util
import itertools
import json
import re
from pathlib import Path
from encode import sha
from oracle import encrypt,literal_decode,parse_model,physical_model,scan_cnf

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def domains(schema):
    p,d,s,k=schema['parameter'];assert schema['initial_head_cap']==p and schema['body_head_cap']==k
    for e,(parent,_,_)in enumerate(schema['edges']):assert len(schema['heads'][e])==(p if parent==0 else k)

def native_check(native,image):
    c=native['container'];assert c['Image']==image and not c['State']['Running']
    assert '-solver=kc'in native['args']
    assert c['HostConfig']['NanoCpus']==12*10**9 and c['HostConfig']['Memory']==24*2**30
    mounts=c['Mounts'];assert len(mounts)==1 and mounts[0]['Destination']=='/input'and not mounts[0]['RW']
    assert sha(HERE/(native['tag']+'.log'))==native['log_sha256']

def main():
    result=json.loads((HERE/'result.json').read_bytes());assert result['initial_input_domain']==83 and result['body_input_domain']==41
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    pre=json.loads((HERE/'preflight.json').read_bytes());assert pre['status']=='PASS'
    for path,value in pre['hashes'].items():assert sha(ROOT/path)==value,path
    spec=importlib.util.spec_from_file_location('ordinary_oracle',ROOT/'experiments/naugam_eyes_included/oracle.py')
    ordinary=importlib.util.module_from_spec(spec);spec.loader.exec_module(ordinary)
    roots=0
    for i,case in enumerate(pre['cases']):
        valid=[];old=[]
        for key in itertools.permutations(range(case['parameter'][0])):
            roots+=1
            if literal_decode(case['rows'],key,case['parameter'])is not None:valid.append(list(key))
            if ordinary.literal_decode(case['rows'],key,case['parameter'])is not None:old.append(list(key))
        assert sorted(valid)==sorted(case['valid_keys'])and sorted(old)==sorted(case['ordinary_valid_keys'])
        if i==0:assert len(valid)==48 and not old
        if i==1:assert not valid
        schema=json.loads((HERE/(case['tag']+'_schema.json')).read_bytes());domains(schema)
    assert roots==pre['root_checks']==5280
    smokes=json.loads((HERE/'native_preflight.json').read_bytes())
    for native,case in zip(smokes,pre['cases']):
        native_check(native,result['image']);assert native['status']==('SATISFIABLE'if case['valid_keys']else'UNSATISFIABLE')
        if case['valid_keys']:
            schema=json.loads((HERE/(case['tag']+'_schema.json')).read_bytes());truth=parse_model(HERE/(case['tag']+'.log'),schema['variables'])
            scan_cnf(HERE/(case['tag']+'.cnf'),truth);physical_model(schema,truth)
    original=json.loads((ROOT/'experiments/naugam_two_card_tree/sources.json').read_bytes())[1]
    source=json.loads((HERE/'control_source.json').read_bytes());assert source['key']==original['key']
    assert [w[1:]for w in source['inputs']]==[w[1:]for w in original['inputs']]
    assert [w[0]for w in source['inputs']]==list(range(41,50))
    assert source['rows']==encrypt(source['inputs'],source['key'],[83,33,8,41])
    assert not any(a==b for row in source['rows']for a,b in zip(row[1:],row[2:]))
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']];assert sum(map(len,actual))==1036
    assert list(map(len,actual))==list(map(len,source['rows']))
    known_schema=json.loads((HERE/'control_schema.json').read_bytes());known=(HERE/'control_known.bin').read_bytes()
    scan_cnf(HERE/'control.cnf',known);known_physical=physical_model(known_schema,known)
    assert known_physical['key']==source['key']and known_physical['inputs']==source['inputs']
    actual_schema=json.loads((HERE/'actual_schema.json').read_bytes());assert actual_schema['paths']==known_schema['paths']
    cases=[]
    for native in result['outcomes']:
        tag=native['tag'];native_check(native,result['image']);schema=json.loads((HERE/(tag+'_schema.json')).read_bytes());domains(schema)
        assert schema['rows']==(actual if tag=='actual'else source['rows'])and schema['parameter']==[83,33,8,41]
        assert sha(HERE/(tag+'.cnf'))==schema['cnf_sha256']==sha(HERE/'inputs'/(tag+'.cnf'))
        log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text())
        assert 'All solvers are fully initialized and launched'in log and 'Producers: 16, Consumers: 16'in log
        counters=re.findall(r'c\| ([KC])(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|',log)
        report=dict(tag=tag,status=native['status'],variables=schema['variables'],clauses=schema['clauses'],external_stop=native['external_stop'],oom=native['container']['State']['OOMKilled'],
            native_seconds=re.findall(r'Resolution time:\s*([\d.]+) s',log),launch_seconds=re.findall(r'c\[([\d.]+)\] All solvers are fully initialized and launched',log))
        if counters:
            assert len(counters)==16 and all(sorted(int(r[1])for r in counters if r[0]==kind)==list(range(8))for kind in ('K','C'))
            report['worker_totals']=dict(zip(['conflicts','propagations','restarts','decisions'],[sum(int(r[j])for r in counters)for j in range(2,6)]))
        if native['status']=='SATISFIABLE':
            truth=parse_model(HERE/(tag+'.log'),schema['variables']);scan_cnf(HERE/(tag+'.cnf'),truth);physical=physical_model(schema,truth)
            assert physical==native['validation']['physical'];report['states_checked']=physical['states_checked']
            assert all(0<=w[0]<83 and all(0<=h<41 for h in w[1:])for w in physical['inputs'])
            if tag=='control':
                assert native['key_equal']==(physical['key']==source['key'])
                assert native['input_matches']==sum(a==b for w,v in zip(physical['inputs'],source['inputs'])for a,b in zip(w,v))
                report.update(key_equal=native['key_equal'],input_matches=native['input_matches'])
        if tag=='control':assert native['status']!='UNSATISFIABLE'
        cases.append(report)
    audit=dict(status='PASS',tiny_roots=roots,header_double_positive_keys=48,body_double_negative=True,cases=cases,
        first_input_domain=83,body_input_domain=41,historical_solution=False,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'check.py',HERE/'result.json',HERE/'preflight.json',HERE/'native_preflight.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))

if __name__=='__main__':main()
