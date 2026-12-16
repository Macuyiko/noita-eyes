import hashlib
import json
import random
import subprocess
import sys
import time
from pathlib import Path
import numpy as np

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT/'experiments/naugam_swap_flow'))
from run import encrypt,model,physical_vector
PARAM=(29,12,2,14)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x): (HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def main():
    cp=ROOT/'data/corpus.json'; assert sha(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads(cp.read_bytes()); assert sum(len(corpus['full'][n]) for n in corpus['names'])==1036
    sources=[]; outcomes=[]
    for case in range(2):
        rng=random.Random(848000+case); key=rng.sample(range(29),29); words=[[rng.randrange(14) for _ in range(116)] for _ in range(3)]
        rows=encrypt(words,key,PARAM); sources.append(dict(seed=848000+case,key=key,words=words,full=rows,train=[r[:87] for r in rows]))
    save('controls.json',sources)
    for case,source in enumerate(sources):
        save(f'case{case}_request.json',dict(case=case,rows=source['train'],parameter=PARAM))
        known=model(source['train'],PARAM); truth=physical_vector(source['train'],source['key'],known,PARAM)
        assert np.max(np.abs(known['eq']@truth-known['b']))==0 and np.max(known['ub']@truth-known['bub'])<=0
        np.savez_compressed(HERE/f'case{case}_truth.npz',primal=truth); del known,truth
        start=time.monotonic()
        with (HERE/f'case{case}.log').open('w',encoding='utf-8') as log:
            process=subprocess.Popen([sys.executable,'-B',str(HERE/'worker.py'),str(case)],stdout=log,stderr=subprocess.STDOUT)
            stop=False
            try: code=process.wait(timeout=180)
            except subprocess.TimeoutExpired: stop=True; process.kill(); code=process.wait()
        rec=dict(case=case,external_seconds=time.monotonic()-start,exitcode=code,external_stop=stop,reserve_matches=None,exact_key=False)
        path=HERE/f'case{case}_result.json'
        if path.exists():
            rec['native']=json.loads(path.read_bytes()); found=rec['native']['key']
            if found is not None:
                predicted=encrypt(source['words'],found,PARAM); rec['exact_key']=found==source['key']
                rec['reserve_matches']=sum(a==b for r,s in zip(predicted,source['full']) for a,b in zip(r[87:],s[87:]))
        outcomes.append(rec); print('CASE TERMINAL',rec,flush=True)
        save('result.json',dict(parameter=PARAM,outcomes=outcomes,actual_fit=False,
             hashes={str(p.relative_to(ROOT)):sha(p) for p in [HERE/'PLAN.md',HERE/'run.py',HERE/'worker.py',HERE/'controls.json',
               ROOT/'experiments/naugam_swap_flow/run.py',cp]+[p for p in HERE.iterdir() if p.name.startswith('case') and p.is_file()]}))
        if not rec['exact_key'] or rec['reserve_matches']!=87: break

if __name__=='__main__': main()
