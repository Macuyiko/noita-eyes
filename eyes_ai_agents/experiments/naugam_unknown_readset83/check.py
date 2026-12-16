import hashlib
import json
import random
import re
import time
from pathlib import Path
from oracle import physical_model,scan_cnf,parse_model,encrypt

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()


def stationary(rows,key,param):
    p,d,s=param;used=set();words=[]
    assert key[0]==rows[0][0]
    for row in rows:
        slots=list(key);loc=[slots.index(c)for c in range(p)];clock=0;word=[]
        for c in row:
            x=loc[c];head=(x+clock)%p
            assert(head-1)%p not in used and(head+1)%p not in used
            used.add(head);word.append(head);y=(x+d)%p;other=slots[y]
            slots[x],slots[y]=slots[y],slots[x];loc[c],loc[other]=y,x;clock=(clock+s)%p
        words.append(word)
    return words


def main():
    started=time.monotonic();result=json.loads((HERE/'result.json').read_bytes())
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    old=ROOT/'experiments/naugam_unknown_readset';previous=json.loads((old/'audit.json').read_bytes())
    assert previous['status']=='PASS'and previous['recovery_gate_pass']
    for name in ['encode.py','core.py','oracle.py','core_oracle.py']:assert sha(HERE/name)==sha(old/name)
    src=json.loads((HERE/'control_source.json').read_bytes());p,d,s=src['parameter']
    assert [p,d,s]==[83,17,67]and src['seed']==870200 and src['reserve_each']==23
    # Check the claimed affine transport of the community offset, not numeric CT.
    assert 41*81%83==1 and 33*81%83==d and 8*81%83==s
    read=[];position=0
    for gap in[3]*9+[2]*28:read.append(position);position+=gap
    assert read==src['read_set']and position==83
    assert all((h+1)%83 not in read for h in read)
    assert all(h in read or(h-1)%83 in read or(h+1)%83 in read for h in range(83))
    rng=random.Random(870200);assert rng.sample(range(p),p)==src['key']
    words=[[rng.choice(read)for _ in word]for word in src['words']]
    for i,word in enumerate(words):word[0]=read[i]
    assert words==src['words']and encrypt(words,src['key'],(p,d,s,p))==src['full']
    training=[w[:-23]for w in words];train=[r[:-23]for r in src['full']]
    assert train==src['train']and sum(map(len,train))==829
    assert {h for word in training for h in word}==set(read)
    assert {c for row in train for c in row}==set(range(83))
    assert not any(a==b for row in src['full']for a,b in zip(row,row[1:]))
    raw=json.loads((ROOT/'data/corpus.json').read_bytes())
    assert [len(raw['full'][n])for n in raw['names']]==list(map(len,src['full']))
    assert not result['actual_fit']and result['actual_cells_loaded']==1036
    schema=json.loads((HERE/'source0_schema.json').read_bytes())
    assert schema['rows']==train and schema['parameter']==[p,d,s,p]
    assert len(schema['heads'][0])==p and schema['free_readset']and schema['gauge']=='first_panel_first_input0'
    known=(HERE/'source0_known.bin').read_bytes();knownrec=json.loads((HERE/'source0_known.json').read_bytes())
    assert sha(HERE/'source0_known.bin')==knownrec['known_sha256']
    certificate=scan_cnf(HERE/'source0.cnf',known);physical=physical_model(schema,known)
    assert physical['key']==src['key']and physical['inputs']==training
    assert stationary(train,physical['key'],(p,d,s))==training
    assert physical['states_checked']==knownrec['states']==830
    rec=result['outcome'];container=rec['container'];state=container['State'];host=container['HostConfig']
    assert container['Image']==result['image']and not state['Running']and not state['OOMKilled']
    assert not rec['external_stop']and rec['seconds']<660
    assert host['Memory']==32*2**30 and host['NanoCpus']==16*10**9
    mount=container['Mounts'];assert len(mount)==1 and mount[0]['Destination']=='/input'and not mount[0]['RW']
    assert [f.name for f in(HERE/'inputs').iterdir()]==['source0.cnf']
    for option in['-solver=k','-c=16','-t=600','-shr-strat=1']:assert option in rec['args']
    assert sha(HERE/'source0.cnf')==schema['cnf_sha256']==sha(HERE/'inputs/source0.cnf')
    log=re.sub(r'\x1b\[[0-9;]*m','',(HERE/'source0.log').read_text())
    assert sha(HERE/'source0.log')==rec['log_sha256']
    assert rec['status']==re.findall(r'^s\s+(SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$',log,re.M)[-1]
    stats=re.findall(r'^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|\s*(\d+)',log,re.M)
    assert sorted(int(r[0])for r in stats)==list(range(16))and all(int(r[1])>0 for r in stats)
    assert 'All solvers are fully initialized and launched'in log and 'Producers: 16, Consumers: 16'in log
    seconds=float(re.search(r'Resolution time:\s*([\d.]+)',log)[1])
    exact=False;reserve=None;returned=None
    if rec['status']=='SATISFIABLE':
        truth=parse_model(HERE/'source0.log',schema['variables']);returned=scan_cnf(HERE/'source0.cnf',truth)
        fitted=physical_model(schema,truth);assert stationary(train,fitted['key'],(p,d,s))==fitted['inputs']
        exact=fitted['key']==src['key']and fitted['inputs']==training
        prediction=encrypt(words,fitted['key'],(p,d,s,p))
        reserve=sum(a==b for row,target in zip(prediction,src['full'])for a,b in zip(row[-23:],target[-23:]))
        assert rec['key_equal']==(fitted['key']==src['key'])and rec['training_heads_equal']==(fitted['inputs']==training)
        assert reserve==rec['reserve_matches']
    else:assert rec['status']=='UNKNOWN'and rec['reserve_matches']is None
    assert rec['recovery_gate_pass']==(exact and reserve==207)
    audit=dict(status='PASS',previous29_gate_pass=True,known_certificate=certificate,returned_certificate=returned,
        states_checked=830,native_status=rec['status'],native_seconds=seconds,overall_seconds=rec['seconds'],
        recovery_gate_pass=rec['recovery_gate_pass'],reserve=reserve,
        conflicts=sum(int(r[1])for r in stats),propagations=sum(int(r[2])for r in stats),workers_searched=16,
        seconds=time.monotonic()-started,hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'check.py',HERE/'result.json']})
    target=HERE/'audit.json'
    if target.exists():
        frozen=json.loads(target.read_bytes())
        assert {k:v for k,v in audit.items()if k!='seconds'}=={k:v for k,v in frozen.items()if k!='seconds'}
        audit=frozen # Preserve registered audit hashes across read-only revalidation.
    else:target.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
