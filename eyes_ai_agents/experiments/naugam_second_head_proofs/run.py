"""Disjoint declared-second-head CNFs with literal source controls and independent LRAT checks."""
import concurrent.futures
import hashlib
import json
import random
import subprocess
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
BASE=ROOT/'experiments/naugam_eyes_included'
CERT=ROOT/'experiments/naugam_checked_included'
TOOLS=ROOT/'experiments/three_slot_lrat'
sys.path.insert(0,str(BASE))
import encode,oracle

def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def units(schema,q):
    r=(q-8)%83
    bits=schema['root'][r]
    return [schema['heads'][path[1]][q] for path in schema['paths']]+[v if 66>>i&1 else -v for i,v in enumerate(bits)]

def controls(rows,schema):
    rng=random.Random(1012)
    result=[]
    for q in range(41):
        r=(q-8)%83
        key=list(range(83))
        rng.shuffle(key)
        i=key.index(66)
        key[r],key[i]=key[i],key[r]
        choices=[h for h in range(41) if h!=r and (h+33)%83!=r]
        first=rng.sample(choices,9)
        words=[[h,q]+[rng.randrange(41) for _ in row[2:]] for h,row in zip(first,rows)]
        ct=oracle.encrypt(words,key,[83,33,8,41])
        assert len(set(x[0] for x in ct))==9 and all(x[1]==66 for x in ct)
        assert oracle.literal_decode(ct,key,[83,33,8,41])==words
        source_sha=hashlib.sha256(bytes(key)).hexdigest()
        if q in (0,40):
            circuit,s=encode.build(ct,(83,33,8,41))
            truth=encode.values(s,key,words)
            assert s['paths']==schema['paths'] and units(s,q)==units(schema,q)
            assert encode.verify_clauses(circuit.clauses,truth)==3372038
            assert all(bool(truth[abs(v)])==(v>0) for v in units(s,q))
            del circuit,s,truth
        result.append(dict(q=q,key_sha256=source_sha,rows_sha256=encode.digest(ct),input_sha256=encode.digest(words)))
    return result
def main():
    data=json.loads((ROOT/'data/corpus.json').read_text())
    rows=[data['full'][n] for n in data['names']]
    schema=json.loads((BASE/'actual_schema.json').read_text())
    cnf=BASE/'actual.cnf'
    assert schema['rows']==rows and sum(map(len,rows))==1036 and sha(cnf)==json.loads((CERT/'result.json').read_text())['cnf_sha256']
    assert len({r[0] for r in rows})==9 and all(r[0]!=66 and r[1]==66 for r in rows)
    fixture=controls(rows,schema)
    prep=HERE/'base'
    prep.mkdir(exist_ok=True)
    with cnf.open('rb') as f:
        header=f.readline()
        payload=f.read()
    assert header==b'p cnf 702982 3372038\n'
    (prep/'payload').write_bytes(payload)
    hashes=[]
    for q in range(41):
        u=units(schema,q)
        h=b'p cnf 702982 3372054\n'
        suffix=''.join(f'{v} 0\n' for v in u).encode()
        (HERE/f'q{q}.units').write_bytes(suffix)
        (HERE/f'q{q}.header').write_bytes(h)
        dig=hashlib.sha256(h)
        dig.update(payload)
        dig.update(suffix)
        hashes.append(dig.hexdigest())
    del payload
    info=dict(original_sha256=sha(cnf),controls=fixture,case_sha256=hashes,corpus_sha256=sha(ROOT/'data/corpus.json'))
    (HERE/'setup.json').write_text(json.dumps(info,indent=2))
    print('41 physical controls and both full endpoint certificates passed',flush=True)
    image=json.loads((CERT/'result.json').read_text())['image']
    def process(q):
        name=f'eyes-n1012-q{q}'
        cmd=['docker','run','--rm','--name',name,'--cpus=1','--memory=5g','--mount',f'type=bind,source={HERE},target=/out','--mount',f'type=bind,source={prep},target=/case,readonly','--mount',f'type=bind,source={TOOLS},target=/tools,readonly','--entrypoint','/bin/sh',image,'/out/solve.sh',str(q)]
        start=time.monotonic()
        with (HERE/f'q{q}.log').open('wb') as log:
            rc=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,timeout=340).returncode
        txt=(HERE/f'q{q}.log').read_text(errors='replace')
        assert hashes[q]+'  /tmp/case.cnf' in txt
        proven=rc==20 and txt.count('s VERIFIED')==2 and 'solve_exit 20' in txt and 'verify_exit 20' in txt
        rec=dict(q=q,rc=rc,seconds=time.monotonic()-start,verified=proven,log_sha256=sha(HERE/f'q{q}.log'))
        if proven:
            rec['proof_sha256']=sha(HERE/f'q{q}.lrat')
        (HERE/f'q{q}.json').write_text(json.dumps(rec,indent=2))
        print(q,rc,proven,round(rec['seconds']),flush=True)
        return rec
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as pool:
        records=list(pool.map(process,range(41)))
    (HERE/'result.json').write_text(json.dumps(records,indent=2))
if __name__=='__main__':
    main()
