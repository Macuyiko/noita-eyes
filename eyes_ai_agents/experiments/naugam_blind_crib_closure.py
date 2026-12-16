"""Second-stage retrieval trial: use fixed-head triangle closure after the capacity sieve."""
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import hashlib
import json
import random
import re
import numpy as np
from naugam_blind_crib_capacity import ROOT,physical,runbank
from hermetic_naugam_returns import screen


def closure(job):
    i,r,pt,ct=job
    return (i,r) if screen(pt,ct,r) else None


def refine(pool,bank,ct,passed):
    return [p for p in pool.map(closure,[(i,r,bank[i,:len(ct)].tolist(),ct) for i,r in passed],chunksize=4) if p is not None]


def main():
    first=Path(__file__).with_name('naugam_blind_crib_capacity.json')
    old=json.loads(first.read_bytes())
    source=ROOT/'experiments/kalevala_source/resources/text.bin'
    corpus=ROOT/'data/corpus.json'
    prose=re.sub('[^a-z]','',source.read_bytes().decode('utf-8-sig').lower())
    bank=np.array([[ord(c)-97 for c in prose[j:j+96]] for j in old['offsets']])
    rng=random.Random(1494002)
    controls=[]
    target={}
    with ProcessPoolExecutor(max_workers=8) as pool:
        for i,d,s in [(8,19,21),(56,32,8),(117,13,31)]:
            ct,key=physical(bank[i],d,s,rng)
            rate=s*pow(d,-1,83)%83
            ans=runbank(bank,ct)
            after=refine(pool,bank,ct,ans['passed'])
            assert (i,rate) in after
            print('fresh',i,rate,'before',len(ans['passed']),'after',after,flush=True)
            controls.append(dict(index=i,rate=rate,before=len(ans['passed']),after=after,keyHash=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest()))
        gate=all(c['after']==[(c['index'],c['rate'])] for c in controls)
        if gate:
            rows=json.loads(corpus.read_bytes())['full']
            assert sum(map(len,rows.values()))==1036
            for n,row in rows.items():
                target[n]={}
                for mode,w in [('original',row[1:97]),('rotated',row[49:97]+row[1:49])]:
                    assert len(w)==96
                    first_pass=runbank(bank,w)['passed']
                    after=refine(pool,bank,w,first_pass)
                    target[n][mode]=dict(before=len(first_pass),after=after)
                print(n,target[n],flush=True)
    files=(source,corpus,first,Path(__file__),Path(__file__).with_name('hermetic_naugam_returns.py'),Path(__file__).with_name('naugam_blind_crib_capacity.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(gate=gate,controls=controls,target=target,coords='raw [1,97) per panel; target gated, previously exposed',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))

if __name__=='__main__':main()
