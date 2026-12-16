from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import numpy as np
import numerical as N
from primitives import trial_delta

HERE=Path(__file__).resolve().parent;OUT=HERE/'results'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def scalar(segments,key,quad,p):
    size=len(p);decoded=[[int(key[v]) for v in row] for row in segments];counts=Counter(v for row in decoded for v in row);length=sum(map(len,decoded));values=[]
    for row in decoded:
        for j in range(len(row)-3):
            code=0
            for c in row[j:j+4]:code=code*size+c
            values.append(float(quad[code]))
    return math.fsum(values)-math.fsum(n*math.log(n/(length*p[v])) for v,n in counts.items())
def main():
    rng=np.random.default_rng(2026110399);records=[]
    for i in range(128):
        size=int(rng.integers(3,8));p=rng.random(size)+.1;p/=sum(p);weights=rng.random((size**3,size))+.1;weights/=weights.sum(axis=1)[:,None];quad=np.log(weights).ravel()
        segments=[rng.integers(0,60,size=n,dtype=np.int64) for n in [12,15,17]];key=rng.integers(0,size,size=60,dtype=np.int64);old=key.copy();grams,counts,affected,sizes=N.layout(segments);lettercounts=np.bincount(key.repeat(counts),minlength=size).astype(np.int64)
        mono=N.monogram(sum(map(len,segments)),p);scores=np.array([quad[((key[a]*size+key[b])*size+key[c])*size+key[d]] for a,b,c,d in grams]);marks=np.zeros(len(grams),dtype=np.int64);touched=np.empty(len(grams),dtype=np.int64);temporary=np.empty(len(grams),dtype=np.float64)
        first=int(rng.integers(60));second=-1
        if i%2:second=next(j for j in range(60) if key[j]!=key[first]);new=int(key[second])
        else:new=(int(key[first])+1)%size
        before=scalar(segments,key,quad,p);delta,length,mass=trial_delta(key,first,second,new,counts,lettercounts,grams,affected,sizes,quad,mono,size,scores,marks,1,touched,temporary)
        after=scalar(segments,key,quad,p);assert math.isclose(delta,after-before,abs_tol=1e-7)
        lettercounts[int(old[first])]-=mass;lettercounts[new]+=mass
        for j in range(length):scores[touched[j]]=temporary[j]
        cached=float(sum(scores))+sum(mono[j,lettercounts[j]] for j in range(size));assert math.isclose(cached,after,abs_tol=1e-7)
        key[:]=old;assert math.isclose(scalar(segments,key,quad,p),before,abs_tol=1e-9)
        records.append(dict(case=i,delta=float(delta),before=before,after=after,cached=cached,first=first,second=second,new=new,input_sha256=N.digest(dict(segments=[r.tolist() for r in segments],key=old.tolist(),quad=quad.tolist(),p=p.tolist()))))
    negative=OUT/'preflight_negatives';negative.mkdir();actual=json.loads((OUT/'en_space/actual/input.json').read_text());sources=json.loads((OUT/'en_space/actual/source.json').read_text());negatives=[]
    for kind in ['suffix','mapping']:
        folder=negative/kind;folder.mkdir();data=json.loads(json.dumps(actual))
        if kind=='suffix':data['prefixes'][0].append(sources['classes'][0][len(data['prefixes'][0])])
        else:data['known_mapping']=[0]*60
        save(folder/'input.json',data);r=subprocess.run([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],capture_output=True,text=True,encoding='utf-8',timeout=30)
        assert r.returncode!=0 and not r.stdout.strip() and not (folder/'events.jsonl').exists()
        (folder/'stderr.txt').write_text(r.stderr,encoding='utf-8');negatives.append(dict(kind=kind,exitcode=r.returncode,input_sha256=sha(folder/'input.json'),stderr_sha256=sha(folder/'stderr.txt'),no_fit_enter=True))
    save(OUT/'preflight.json',dict(status='PASS',seed=2026110399,cases=records,negatives=negatives,preparation_sha256=sha(OUT/'preparation.json'),
        hashes={f:sha(HERE/f) for f in ['primitives.py','numerical.py','worker.py','preflight.py']}))
    print('N99PASS128delta/cache/restorechecks+2realworkerpayloadnegatives/no_fit',flush=True)
if __name__=='__main__':main()
