import hashlib
import itertools as it
import json
import math
import random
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
            x=loc[c];head=(x+clock)%p
            if (head-1)%p in used or(head+1)%p in used:return None
            used.add(head);word.append(head)
            y=(x+d)%p;other=slots[y]
            slots[x],slots[y]=slots[y],slots[x];loc[c],loc[other]=y,x
            clock=(clock+s)%p
        words.append(word)
    return words


def regenerate(src):
    rng=random.Random(src['seed']);p,d,s=src['parameter']
    assert rng.sample(range(p),p)==src['key']
    words=[[rng.choice(src['read_set'])for _ in w]for w in src['words']]
    for i,w in enumerate(words):w[0]=src['read_set'][i]
    assert words==src['words']and encrypt(words,src['key'],(p,d,s,p))==src['full']
    assert src['train']==[r[:src['training_length']]for r in src['full']]


def native_check(rec,result):
    container=rec['container'];state=container['State'];host=container['HostConfig']
    assert not state['Running']and not state['OOMKilled']and not rec['external_stop']
    assert container['Image']==result['image']
    assert host['Memory']==32*2**30 and host['NanoCpus']==16*10**9
    mount=container['Mounts'];assert len(mount)==1 and mount[0]['Destination']=='/input'and not mount[0]['RW']
    assert '-solver=k'in rec['args']and '-c=16'in rec['args']and '-shr-strat=1'in rec['args']
    assert all(p.suffix=='.cnf'for p in(HERE/'inputs').iterdir())
    tag=rec['tag'];log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/(tag+'.log')).read_text())
    assert sha(HERE/(tag+'.log'))==rec['log_sha256']
    assert rec['status']==re.findall(r'^s\s+(SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$',log,re.M)[-1]
    schema=json.loads((HERE/(tag+'_schema.json')).read_bytes())
    assert sha(HERE/(tag+'.cnf'))==schema['cnf_sha256']==sha(HERE/'inputs'/(tag+'.cnf'))
    if rec['status']=='SATISFIABLE':
        t=parse_model(HERE/(tag+'.log'),schema['variables'])
        certificate=scan_cnf(HERE/(tag+'.cnf'),t);physical=physical_model(schema,t)
        assert stationary(schema['rows'],physical['key'],schema['parameter'][:3])==physical['inputs']
        return dict(certificate=certificate,physical=physical)
    return None


def main():
    start=time.monotonic();result=json.loads((HERE/'result.json').read_bytes());pre=json.loads((HERE/'preflight.json').read_bytes())
    for report in [result,pre]:
        for path,value in report['hashes'].items():assert sha(ROOT/path)==value,path
    assert sha(HERE/'core.py')==sha(ROOT/'experiments/naugam_eyes_included/encode.py')
    assert sha(HERE/'core_oracle.py')==sha(ROOT/'experiments/naugam_eyes_included/oracle.py')
    assert pre['gate_assignments_checked']==16 and pre['mask_assignments_checked']==680
    roots=0;tiny=[]
    regenerate(json.loads((HERE/'tiny_source.json').read_bytes()))
    for case in pre['cases']:
        rows=case['fixture']['rows'];param=case['fixture']['parameter'];p=param[0];anchor=rows[0][0]
        valid=[];maxsets=[set(a)for a in it.combinations(range(p),p//2)if all((h+1)%p not in a for h in a)]
        for tail in it.permutations([c for c in range(p)if c!=anchor]):
            roots+=1;key=[anchor,*tail];decoded=stationary(rows,key,param)
            if decoded is not None:valid.append(key)
        assert valid==case['valid_keys']
        extensible=sum(any({h for w in stationary(rows,key,param)for h in w}<=m for m in maxsets)for key in valid)
        assert extensible==case['maximum_readset_feasible_roots']
        tiny.append(dict(tag=case['tag'],keys=len(valid),maximum_readset_feasible_roots=extensible))
    assert roots==pre['root_permutations_checked']==40392
    assert tiny[-1]['keys']==1 and tiny[-1]['maximum_readset_feasible_roots']==0
    assert tiny[1]['keys']==0
    smokes=json.loads((HERE/'native_preflight.json').read_bytes())
    assert [r['status']for r in smokes]==['SATISFIABLE','UNSATISFIABLE','SATISFIABLE']
    for rec in smokes:native_check(rec,result)
    src=json.loads((HERE/'control_source.json').read_bytes());regenerate(src)
    assert src['parameter']==[29,28,2]and src['seed']==870100
    read=set(src['read_set']);assert len(read)==11
    assert all((h+1)%29 not in read for h in read)
    assert all(h in read or(h-1)%29 in read or(h+1)%29 in read for h in range(29))
    words=[w[:87]for w in src['words']]
    assert {h for w in words for h in w}==read
    assert {c for r in src['train']for c in r}==set(range(29))
    schema=json.loads((HERE/'source0_schema.json').read_bytes());known=(HERE/'source0_known.bin').read_bytes()
    assert schema['rows']==src['train']and schema['parameter']==[29,28,2,29]
    cert=scan_cnf(HERE/'source0.cnf',known);knownphysical=physical_model(schema,known)
    assert knownphysical['key']==src['key']and knownphysical['inputs']==words
    rec=result['outcome'];returned=native_check(rec,result)
    log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/'source0.log').read_text())
    stats=re.findall(r'^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)',log,re.M)
    assert sorted(int(r[0])for r in stats)==list(range(16))and all(int(r[1])>0 for r in stats)
    assert 'All solvers are fully initialized and launched'in log and 'Producers: 16, Consumers: 16'in log
    seconds=float(re.search(r'Resolution time:\s*([\d.]+)',log)[1])
    assert '-t=120'in rec['args']and rec['seconds']<180
    exact=False;reserve=None
    if returned:
        physical=returned['physical'];exact=physical['key']==src['key']and physical['inputs']==words
        prediction=encrypt(src['words'],physical['key'],schema['parameter'])
        reserve=sum(a==b for r,v in zip(prediction,src['full'])for a,b in zip(r[87:],v[87:]))
        assert rec['key_equal']==(physical['key']==src['key'])and rec['training_heads_equal']==(physical['inputs']==words)
        assert reserve==rec['reserve_matches']
    assert rec['recovery_gate_pass']==(exact and reserve==87)
    assert result['actual_fit']is False and result['actual_cells_loaded']==1036
    audit=dict(status='PASS',root_permutations_checked=roots,tiny=tiny,known_certificate=cert,
        known_states=knownphysical['states_checked'],native_seconds=seconds,native_status=rec['status'],
        recovery_gate_pass=rec['recovery_gate_pass'],reserve=reserve,
        conflicts=sum(int(r[1])for r in stats),propagations=sum(int(r[2])for r in stats),workers_searched=16,
        seconds=time.monotonic()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'check.py',HERE/'result.json',HERE/'preflight.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
