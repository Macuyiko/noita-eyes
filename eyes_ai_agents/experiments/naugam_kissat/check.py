"""Independent payload/literal audit and physical gate for the frozen CNF."""
import hashlib,importlib.util,json,re,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'experiments/naugam_eager_cnf'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True).encode()).hexdigest()
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def literals(path):
    truth={}
    with path.open()as f:
        for line in f:
            if not line.startswith('v '):continue
            for lit in map(int,line.split()[1:]):
                if not lit:continue
                assert abs(lit)not in truth;truth[abs(lit)]=lit>0
    return truth
def check_clauses(path,truth=None):
    count=maximum=0
    with path.open()as f:
        for line in f:
            if not line.strip()or line.startswith(('c','p')):continue
            clause=list(map(int,line.split()));assert clause[-1]==0
            maximum=max(maximum,max(map(abs,clause)))
            if truth is not None:assert any(truth.get(abs(lit))is(lit>0)for lit in clause[:-1])
            count+=1
    return maximum,count
def physical(truth):
    prior=module('frozen_independent_physics',OLD/'audit.py');src=json.loads((OLD/'source.json').read_text());oldcontrol=json.loads((OLD/'control.json').read_text())['result'];train=[src['rows'][i]for i in prior.TRAIN]
    words=list(map(tuple,oldcontrol['words']));tr,groups,dom,cliques,packed=prior.C.reconstruct(train,tuple(oldcontrol['parameter']),words)
    schema=json.loads((OLD/'control_schema.json').read_text());values={}
    for variable,options in schema['primary'].items():
        chosen=[position for position,lit in options if truth.get(lit)is True];assert len(chosen)==1;values[int(variable)]=chosen[0]
    deck=[None]*83
    for card in tr['live'][0]:
        pos=values[groups[0,card]];assert deck[pos]is None;deck[pos]=card
    assert sorted(deck)==list(range(83));decoded=prior.D.decode(train,deck,(83,33,8,41));assert decoded is not None
    assert all(decoded[a][u+1:u+length]==decoded[b][v+1:v+length]for a,u,b,v,length in words)
    rename={};inverse={};consistent=True
    for p,word in zip(prior.TRAIN,decoded):
        for a,b in zip(src['inputs'][p],word,strict=True):
            if rename.get(a,b)!=b or inverse.get(b,a)!=a:consistent=False
            rename[a]=b;inverse[b]=a
    result=dict(physical_key=True,key=deck,key_sha256=digest(deck),decoded_training=decoded,training_alignment=consistent)
    if not consistent:result.update(passed=False,reason='training input pattern not identified');return result
    frozen=dict(sorted(rename.items()));predictions=[]
    for p in prior.RESERVE:
        state=deck.copy();out=[]
        for original in src['inputs'][p]:
            assert original in frozen;h=frozen[original];out.append(state[h]);j=(h+33)%83;state[h],state[j]=state[j],state[h];state=state[-8:]+state[:-8]
        predictions.append(out)
    truthrows=[src['rows'][p]for p in prior.RESERVE];result.update(passed=predictions==truthrows,rename=frozen,rename_sha256=digest(frozen),predictions=predictions,reserve_cells=sum(map(len,truthrows)))
    return result
def main():
    start=time.monotonic();rec=json.loads((HERE/'result.json').read_text());adapters=json.loads((HERE/'adapters.json').read_text());checks=[]
    for row in adapters:
        path=HERE/'inputs'/(row['tag']+'.cnf');payload=hashlib.sha256()
        with path.open('rb')as f:
            header=f.readline().decode().strip();assert header==row['header']
            for block in iter(lambda:f.read(1048576),b''):payload.update(block)
        assert payload.hexdigest()==sha(OLD/(row['tag']+'.cnf'))==row['payload_sha256'];assert sha(path)==row['file_sha256']
        maximum,count=check_clauses(OLD/(row['tag']+'.cnf'));assert header==f'p cnf {maximum} {count}'
        checks.append(dict(tag=row['tag'],variables=maximum,clauses=count))
    assert checks[-1]==dict(tag='control',variables=3124773,clauses=12408575)
    prioraudit=json.loads((OLD/'audit.json').read_text());assert prioraudit['status']=='PASS'and prioraudit['control']['model_sha256']==adapters[-1]['payload_sha256'];assert prioraudit['control']['clauses_checked']==12408575
    schema=json.loads((OLD/'control_schema.json').read_text());profile=json.loads((HERE/'encoding_profile.json').read_text())
    assert profile['schema_sha256']==sha(OLD/'control_schema.json')and profile['position_variables']==len(schema['primary'])
    assert profile['primary_one_hot_booleans']==sum(map(len,schema['primary'].values()))
    assert profile['sequential_amo_auxiliaries']==sum(len(aux)for group,aux in schema['amo'])
    assert profile['swap_touch_auxiliaries']==len(schema['touch'])
    assert profile['category_total']==profile['total_booleans']==schema['boolean_variables']==3124773
    assert profile['category_total']==sum(profile[k]for k in ['primary_one_hot_booleans','sequential_amo_auxiliaries','swap_touch_auxiliaries'])
    build=json.loads((HERE/'build.json').read_text());assert build['exit_code']==0 and build['binary_sha256']==sha(HERE/'kissat')and build['archive_sha256']==sha(HERE/'source.tar.gz')
    assert 'All 869 test jobs succeeded'in(HERE/'build.log').read_text()
    preflight=json.loads((HERE/'preflight.json').read_text());assert preflight==rec['preflight']and len(preflight)==14;clauses=0
    for r in preflight:
        log=HERE/(r['tag']+'.log');assert sha(log)==r['log_sha256'];assert not r['external_stop']and not r['state']['OOMKilled']and not r['state']['Running']
        expected='UNSATISFIABLE'if r['tag']=='unsat'else'SATISFIABLE';assert r['status']==expected;assert r['exit_code']==(20 if expected=='UNSATISFIABLE'else 10)
        if expected=='SATISFIABLE':
            path=HERE/'sat.cnf'if r['tag']=='sat'else OLD/(r['tag']+'.cnf');truth=literals(log);maximum,count=check_clauses(path,truth);assert r['literal_check']==dict(variables=len(truth),clauses_checked=count);clauses+=count
    native=rec['control'];assert native==json.loads((HERE/'control.json').read_text());assert sha(HERE/'control.log')==native['log_sha256'];assert not native['state']['Running']and not native['state']['OOMKilled'];text=(HERE/'control.log').read_text();assert '--time=600'in native['args']and '--cpus=1'in native['args']and '--memory=32g'in native['args']
    assert native['status']in ['SATISFIABLE','UNKNOWN','UNSATISFIABLE'];assert native['status']!='UNSATISFIABLE','Unexpected UNSAT contradicts known source certificate'
    gate=dict(passed=False,reason='no Boolean model')
    if native['status']=='SATISFIABLE':
        truth=literals(HERE/'control.log');maximum,count=check_clauses(OLD/'control.cnf',truth);assert count==12408575;gate=physical(truth)
    else:assert native['exit_code']==0 and not re.search(r'^v ',text,re.M)
    stats={}
    for name in ['conflicts','decisions','propagations','process-time','maximum-resident-set-size']:
        found=re.findall(r'^c '+re.escape(name)+r':\s+([^\n]+)',text,re.M)
        if found:stats[name]=found[-1].strip()
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    audit=dict(status='PASS',adapters=checks,preflight_clauses_checked=clauses,native_status=native['status'],stats=stats,physical_gate=gate,known_satisfiable_certificate_reused=prioraudit['control'],seconds=time.monotonic()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in [HERE/'PLAN.md',HERE/'run.py',HERE/'run_headerless.py',HERE/'result.json',HERE/'check.py',HERE/'control.log',HERE/'adapters.json',HERE/'encoding_profile.json',OLD/'audit.py',OLD/'audit.json',OLD/'control_schema.json',OLD/'source.json',ROOT/'data/corpus.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit))
if __name__=='__main__':main()
