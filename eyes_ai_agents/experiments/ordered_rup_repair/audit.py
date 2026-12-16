import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import threading
import time
import numpy as np

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OLD=ROOT/'experiments/ordered_unsat_proof'
CHECKER=ROOT/'experiments/triple_action_rup/checker.py'
sys.path.insert(0,str(CHECKER.parent));import checker
spec=importlib.util.spec_from_file_location('prior_independent_semantics',OLD/'audit.py');A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    r=json.loads((HERE/'result.json').read_bytes());assert r['complete']
    native=json.loads((HERE/'native_check.json').read_bytes())
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    total=0;checks=[]
    for receipt in r['calibration']+[r['actual']]:
        name=receipt['name'];meta,maps,left,right,actions,kinds,clauses=A.clause_audit(name);total+=len(clauses)
        assert sha(OLD/(name+'.cnf'))==receipt['cnf_sha256'] and sha(OLD/(name+'.meta.json'))==receipt['meta_sha256']
        if receipt['status']=='SAT':
            path=HERE/(name+'.model.json');assert sha(path)==receipt['model_sha256'];model=json.loads(path.read_bytes())
            truth={v for v in model['values'] if v>0};assert A.satisfies(clauses,truth)
            A.replay(maps,{int(k):v for k,v in model['chart'].items()},model['actions'])
        elif receipt['status']=='UNSAT' and receipt['proof_mode']:
            path=HERE/(name+'.drup.gz');assert sha(path)==receipt['proof_sha256']
            if name=='actual':
                assert native['proof_gzip_sha256']==receipt['proof_sha256'] and native['cnf_sha256']==receipt['cnf_sha256']
                assert sha(OLD/'drat-trim.exe')==native['checker_sha256'] and sha(OLD/'drat-trim.c')==native['checker_source_sha256']
                assert sha(HERE/'native_checker.log')==native['log_sha256']
                assert native['verified']==any(line.strip()=='s VERIFIED' for line in (HERE/'native_checker.log').read_text().splitlines())
                checks.append(dict(name=name,original_rup_verdict=receipt['verification'],native_drat_verdict=native['status'],
                                   native_drat_verified=native['verified'],audit_scope='Large proof artifact/log hashes verified; no redundant full proof replay'))
                continue
            proof=gzip.open(path,'rt',encoding='ascii').read().splitlines();assert len(proof)==receipt['proof_lines']
            flag=np.zeros(1,np.int8);timer=threading.Timer(300,lambda:flag.__setitem__(0,1));timer.daemon=True;timer.start();start=time.monotonic()
            try:verdict=checker.verify(receipt['variables'],clauses,proof,flag)
            finally:timer.cancel()
            assert verdict['status']==receipt['verification']['status']
            checks.append(dict(name=name,verdict=verdict,seconds=time.monotonic()-start))
            print(name,verdict['status'],flush=True)
    # Rebuild all partial maps from the sole full corpus, independently of metadata.
    raw=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,raw.values()))==1036
    meta=json.loads((OLD/'actual.meta.json').read_bytes());labels=set(meta['labels'])
    wins=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]
    maps=[{x:y for x,y in zip(raw[a][s:e],raw[b][t:t+e-s]) if x in labels} for a,s,e,b,t in wins]
    assert maps==[{int(k):v for k,v in m.items()} for m in meta['maps']]
    assert checker.verify(1,[[1]],['0'])['status']=='INVALID_OR_INCOMPLETE_PROOF'
    certified=r['certified'] or native['verified']
    out=dict(status='PASS',checked_clauses=total,proof_checks=checks,certified=certified,
             result_sha256=sha(HERE/'result.json'),auditor_sha256=sha(Path(__file__)),checker_sha256=sha(CHECKER),native_check_sha256=sha(HERE/'native_check.json'),
             scope='Frozen semantic CNF regeneration/small-proof replay/large-certificate artifact and checker-log verification; conditional ordered-pair representation only')
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8');print(json.dumps(out,indent=2))


if __name__=='__main__':main()
