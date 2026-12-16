from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import numpy as np
from common import digest,layout,monogram
from primitives import anneal,trial_delta
from numerical import scan
HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def scalar(rows,key,quad,p):
    decoded=[[int(key[v]) for v in row] for row in rows];counts=Counter(v for row in decoded for v in row);N=sum(map(len,decoded));terms=[];size=len(p)
    for row in decoded:
        for j in range(len(row)-3):
            code=0
            for v in row[j:j+4]:code=code*size+v
            terms.append(float(quad[code]))
    return math.fsum(terms)-math.fsum(n*math.log(n/(N*p[v])) for v,n in counts.items())
def main():
    rng=np.random.default_rng(20261103111);records=[]
    for i in range(128):
        size=int(rng.integers(3,8));p=rng.random(size)+.1;p/=sum(p);weights=rng.random((size**3,size))+.1;weights/=weights.sum(axis=1)[:,None];quad=np.log(weights).ravel();rows=[rng.integers(0,82,size=n,dtype=np.int64) for n in [12,15,17]];key=rng.integers(0,size,size=82,dtype=np.int64);key[1]=(key[0]+1)%size;old=key.copy();g,counts,a,s=layout(rows);lettercounts=np.bincount(key.repeat(counts),minlength=size).astype(np.int64);mono=monogram(44,p);cache=np.array([quad[((key[x]*size+key[y])*size+key[z])*size+key[w]] for x,y,z,w in g]);marks=np.zeros(len(g),dtype=np.int64);touched=np.empty(len(g),dtype=np.int64);temporary=np.empty(len(g))
        value,warm,accepted=anneal(g,counts,a,s,quad,mono,p,key,0,i);assert np.array_equal(warm,key) and accepted==0 and math.isclose(value,scalar(rows,key,quad,p),abs_tol=1e-7)
        first=int(rng.integers(82));second=next(j for j in range(82) if key[j]!=key[first]) if i%2 else -1;new=int(key[second]) if second>=0 else (int(key[first])+1)%size;before=scalar(rows,key,quad,p);delta,n,mass=trial_delta(key,first,second,new,counts,lettercounts,g,a,s,quad,mono,size,cache,marks,1,touched,temporary);after=scalar(rows,key,quad,p);assert math.isclose(delta,after-before,abs_tol=1e-7)
        lettercounts[int(old[first])]-=mass;lettercounts[new]+=mass
        for j in range(n):cache[touched[j]]=temporary[j]
        cached=float(sum(cache))+sum(mono[j,lettercounts[j]] for j in range(size));assert math.isclose(cached,after,abs_tol=1e-7);key[:]=old;assert math.isclose(scalar(rows,key,quad,p),before,abs_tol=1e-9)
        table=rng.integers(0,82,size=(int(rng.integers(7,32)),44),dtype=np.uint8);windows=np.array(list(range(0,9))+list(range(12,24))+list(range(27,41)),dtype=np.int64);scores=scan(table,key,quad,mono,windows);literal=[scalar([row[:12],row[12:27],row[27:]],key,quad,p) for row in table];assert np.allclose(scores,literal,atol=1e-7,rtol=0) and int(np.argmax(scores))==int(np.argmax(literal))
        records.append(dict(case=i,before=before,after=after,delta=float(delta),cached=cached,warm_score=value,scan_rows=len(table),scan_max=int(np.argmax(scores)),scan_scores_sha256=hashlib.sha256(scores.tobytes()).hexdigest(),input_sha256=digest(dict(rows=[r.tolist() for r in rows],key=old.tolist(),quad=quad.tolist(),p=p.tolist(),table=table.tolist(),first=first,second=second,new=new))))
    negative=OUT/'preflight_negatives';negative.mkdir();base=json.loads((OUT/'en_space/actual/input.json').read_text());source=json.loads((OUT/'en_space/actual/source.json').read_text());negatives=[]
    for kind in ['truth','suffix']:
        folder=negative/kind;folder.mkdir();data=json.loads(json.dumps(base))
        if kind=='truth':data['known_mapping']=[0]*82
        else:data['raw_prefixes'][0].append(source['raw_rows'][0][len(data['raw_prefixes'][0])])
        save(folder/'input.json',data);r=subprocess.run([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],capture_output=True,text=True,encoding='utf-8',timeout=30);assert r.returncode!=0 and not r.stdout.strip() and not (folder/'events.jsonl').exists();(folder/'stderr.txt').write_text(r.stderr,encoding='utf-8');negatives.append(dict(kind=kind,exitcode=r.returncode,input_sha256=sha(folder/'input.json'),stderr_sha256=sha(folder/'stderr.txt')))
    save(OUT/'preflight.json',dict(status='PASS',seed=20261103111,cases=records,negatives=negatives,preparation_sha256=sha(OUT/'preparation.json'),code={f:sha(HERE/f) for f in ['PROTOCOL.md','codec.py','bootstrap.py','derivation.json','primitives.py','common.py','numerical.py','worker.py','prepare.py','preflight.py']}));print('N111 preflight PASS128warm/delta/cache/whole-small-scan and2actual payload negatives.')
if __name__=='__main__':main()
