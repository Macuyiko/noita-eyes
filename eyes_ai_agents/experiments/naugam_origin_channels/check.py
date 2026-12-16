import hashlib
import itertools as it
import json
import re
import time
from pathlib import Path
from oracle import physical_model,scan_cnf,parse_model,encrypt

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def stationary(rows,key,param):
    p,d,s=param;used=set();words=[]
    if key[0]!=rows[0][0]:return None
    for row in rows:
        slots=list(key);loc=[slots.index(c)for c in range(p)];clock=0;word=[]
        for c in row:
            x=loc[c];h=(x+clock)%p
            if(h-1)%p in used or(h+1)%p in used:return None
            used.add(h);word.append(h);y=(x+d)%p;other=slots[y]
            slots[x],slots[y]=slots[y],slots[x];loc[c],loc[other]=y,x;clock=(clock+s)%p
        words.append(word)
    return words


def native(rec,result):
    tag=rec['tag'];container=rec['container'];state=container['State'];host=container['HostConfig']
    assert not state['Running']and not state['OOMKilled']and not rec['external_stop']
    assert container['Image']==result['image']
    assert host['Memory']==32*2**30 and host['NanoCpus']==16*10**9
    mount=container['Mounts'];assert len(mount)==1 and mount[0]['Destination']=='/input'and not mount[0]['RW']
    assert all(p.suffix=='.cnf'for p in(HERE/'inputs').iterdir())
    for option in ['-c=16','-solver=k','-shr-strat=1']:assert option in rec['args']
    log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text())
    assert sha(HERE/(tag+'.log'))==rec['log_sha256']
    assert re.findall(r'^s\s+(SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$',log,re.M)[-1]==rec['status']
    schema=json.loads((HERE/(tag+'_schema.json')).read_bytes())
    assert sha(HERE/(tag+'.cnf'))==schema['cnf_sha256']==sha(HERE/'inputs'/(tag+'.cnf'))
    physical=None;cert=None
    if rec['status']=='SATISFIABLE':
        truth=parse_model(HERE/(tag+'.log'),schema['variables']);cert=scan_cnf(HERE/(tag+'.cnf'),truth)
        physical=physical_model(schema,truth)
        assert stationary(schema['rows'],physical['key'],schema['parameter'][:3])==physical['inputs']
    seconds=float(re.search(r'Resolution time:\s*([\d.]+)',log)[1])
    stats=re.findall(r'^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)',log,re.M)
    if tag.startswith('source'):
        assert sorted(int(row[0])for row in stats)==list(range(16))and all(int(row[1])>0 for row in stats)
        assert 'All solvers are fully initialized and launched'in log and 'Producers: 16, Consumers: 16'in log
    return dict(native_seconds=seconds,conflicts=sum(int(row[1])for row in stats),
        propagations=sum(int(row[2])for row in stats),returned_certificate=cert,physical=physical)


def exact_prefix(tag):
    previous=ROOT/'experiments/naugam_fresh_channels'
    schema=json.loads((HERE/(tag+'_schema.json')).read_bytes())
    old=json.loads((previous/(tag+'_schema.json')).read_bytes())
    assert schema['origin_base_variables']==old['variables']and schema['origin_base_clauses']==old['clauses']
    assert schema['operations'][:len(old['operations'])]==old['operations']
    for field in ['root','heads','edges','paths','states','active','root_matrix']:
        assert schema[field]==old[field],field
    checked=0
    with(HERE/(tag+'.cnf')).open('rb')as newfile,(previous/(tag+'.cnf')).open('rb')as oldfile:
        next(newfile);next(oldfile)
        for line in oldfile:
            assert next(newfile)==line,(tag,checked)
            checked+=1
        expected=[];allcoords=[]
        rows=schema['rows']
        existing={(r['left'],r['right'],r['raw_position'],r['raw_position'])for r in schema['fresh_proof']['inequalities']}
        for a,b in it.combinations(range(len(rows)),2):
            for t,c in enumerate(rows[a]):
                TA=set(rows[a][:t])
                if len(TA)!=t:continue
                for u,d in enumerate(rows[b]):
                    TB=set(rows[b][:u]);union=TA|TB
                    if len(TB)!=u or c==d or c in union or d in union:continue
                    coord=(a,b,t,u);allcoords.append(coord)
                    if coord not in existing:expected.append(coord)
        assert existing<=set(allcoords)
        assert [(r['left'],r['right'],r['left_raw'],r['right_raw'])for r in schema['origin_proof']['rules']]==allcoords
        assert schema['origin_added_coordinates']==[list(c)for c in expected]
        added=0
        p,_,s,_=schema['parameter']
        for a,b,t,u in expected:
            A=schema['heads'][schema['paths'][a][t]];B=schema['heads'][schema['paths'][b][u]]
            for h,x in enumerate(A):
                y=B[(h+(u-t)*s)%p]
                assert newfile.readline()==f'-{x} -{y} 0\n'.encode();added+=1
        assert not newfile.readline()
    assert checked==old['clauses']
    assert checked+added==schema['clauses']and schema['variables']==old['variables']
    return dict(tag=tag,base_clauses_checked=checked,base_variables=old['variables'],prefix_unchanged=True,
        origin_inequalities=len(expected),origin_clauses_checked=added,unequal_clock_inequalities=sum(t!=u for a,b,t,u in expected))


def main():
    started=time.monotonic();result=json.loads((HERE/'result.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes())
    for record in [result,pre]:
        for path,value in record['hashes'].items():assert sha(ROOT/path)==value,path
    old=ROOT/'experiments/naugam_fresh_channels'
    for name in ['core.py','core_oracle.py','baseline.py','base_oracle.py','oracle.py','root_basis.py','fresh_rule.py']:assert sha(HERE/name)==sha(old/name)
    assert sha(HERE/'fresh_basis.py')==sha(old/'encode.py')
    assert sha(HERE/'origin_rule.py')==sha(ROOT/'experiments/asynchronous_fresh_origins/run.py')
    roots=0;tiny=[];prefixes=[]
    for case in pre['cases']:
        fixture=case['fixture'];rows=fixture['rows'];param=fixture['parameter'];p=param[0];anchor=rows[0][0];valid=[]
        for tail in it.permutations([c for c in range(p)if c!=anchor]):
            roots+=1;key=[anchor,*tail]
            if stationary(rows,key,param)is not None:valid.append(key)
        assert valid==case['valid_keys']
        tag=case['tag'];schema=json.loads((HERE/(tag+'_schema.json')).read_bytes())
        prefixes.append(exact_prefix(tag))
        if 'key'in fixture:
            t=(HERE/(tag+'_known.bin')).read_bytes();scan_cnf(HERE/(tag+'.cnf'),t);phys=physical_model(schema,t)
            assert phys['key']==fixture['key']and phys['inputs']==fixture['inputs']
        tiny.append(dict(tag=tag,valid_keys=len(valid)))
    assert roots==pre['root_permutations_checked']==41280
    smokes=json.loads((HERE/'native_preflight.json').read_bytes())
    assert [r['status']for r in smokes]==['SATISFIABLE','UNSATISFIABLE','SATISFIABLE']
    for rec in smokes:native(rec,result)
    originalpaths={'source29':ROOT/'experiments/naugam_unknown_readset/control_source.json',
        'source83':ROOT/'experiments/naugam_unknown_readset83/control_source.json'}
    known=[];sources={}
    for tag,path in originalpaths.items():
        assert sha(HERE/(tag+'_source.json'))==sha(path)
        src=json.loads(path.read_bytes());sources[tag]=src;schema=json.loads((HERE/(tag+'_schema.json')).read_bytes())
        assert schema['rows']==src['train']and schema['parameter']==[*src['parameter'],src['parameter'][0]]
        assert schema['swap_encoding']=='direct_guarded_destination'
        assert schema['root_channel']=='card_position_bijection'
        prefixes.append(exact_prefix(tag))
        t=(HERE/(tag+'_known.bin')).read_bytes();cert=scan_cnf(HERE/(tag+'.cnf'),t);phys=physical_model(schema,t)
        training=[w[:len(r)]for w,r in zip(src['words'],src['train'])]
        assert phys['key']==src['key']and phys['inputs']==training
        assert stationary(src['train'],src['key'],src['parameter'])==training
        assert encrypt(src['words'],src['key'],schema['parameter'])==src['full']
        known.append(dict(tag=tag,certificate=cert,states_checked=phys['states_checked']))
    reports=[]
    for rec in result['outcomes']:
        tag=rec['tag'];src=sources[tag];schema=json.loads((HERE/(tag+'_schema.json')).read_bytes());info=native(rec,result)
        n=29 if tag=='source29'else 83;budget=120 if n==29 else 600;outer=180 if n==29 else 660
        assert f'-t={budget}'in rec['args']and rec['seconds']<outer
        training=[w[:len(r)]for w,r in zip(src['words'],src['train'])];physical=info.pop('physical');reserve=None;exact=False
        if physical:
            prediction=encrypt(src['words'],physical['key'],schema['parameter'])
            reserve=sum(a==b for row,target,tr in zip(prediction,src['full'],src['train'])for a,b in zip(row[len(tr):],target[len(tr):]))
            exact=physical['key']==src['key']and physical['inputs']==training
            assert rec['key_equal']==(physical['key']==src['key'])and rec['training_heads_equal']==(physical['inputs']==training)
            assert rec['reserve_matches']==reserve
        else:assert rec['status']=='UNKNOWN'and rec['reserve_matches']is None
        passed=exact and reserve==(87 if n==29 else 207)
        assert passed==rec['recovery_gate_pass']
        reports.append(dict(tag=tag,status=rec['status'],gate_pass=passed,reserve=reserve,**info))
    if len(reports)==2:assert reports[0]['gate_pass']
    else:assert len(reports)==1 and not reports[0]['gate_pass']
    assert not result['actual_fit']and result['actual_cells_loaded']==1036
    audit=dict(status='PASS',root_permutations_checked=roots,tiny=tiny,known_sources=known,outcomes=reports,exact_prefixes=prefixes,
        seconds=time.monotonic()-started,hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'check.py',HERE/'result.json',HERE/'preflight.json']})
    target=HERE/'audit.json'
    if target.exists():
        frozen=json.loads(target.read_bytes())
        assert {k:v for k,v in audit.items()if k!='seconds'}=={k:v for k,v in frozen.items()if k!='seconds'}
        audit=frozen
    else:target.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
