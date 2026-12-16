from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import subprocess
import sys
import numpy as np
from common import digest,layout,monogram
from core import trial,total
from structure import MASKS,ALL,LOW,HIGH,initial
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
    rng=np.random.default_rng(20261103102);records=[]
    for i in range(128):
        size=int(rng.integers(3,8));p=rng.random(size)+.1;p/=sum(p);weights=rng.random((size**3,size))+.1;weights/=weights.sum(axis=1)[:,None];quad=np.log(weights).ravel();segments=[rng.integers(0,60,size=n,dtype=np.int64) for n in [12,15,17]];key=rng.integers(0,size,size=60,dtype=np.int64);new=key.copy()
        if i%4==0:new[int(rng.integers(60))]=int(rng.integers(size))
        elif i%4==1:
            a,b=rng.integers(60,size=2);new[a]=key[b];new[b]=key[a]
        elif i%4==2:
            a,b=rng.integers(size,size=2);new[key==a]=b;new[key==b]=a
        else:
            a,b=rng.integers(60,size=2);v=int(rng.integers(size));new[a]=v;new[b]=v
        grams,counts,affected,sizes=layout(segments);lettercounts=np.bincount(key.repeat(counts),minlength=size).astype(np.int64);mono=monogram(sum(map(len,segments)),p);cache=np.array([quad[((key[a]*size+key[b])*size+key[c])*size+key[d]] for a,b,c,d in grams]);oldcache=cache.copy();marks=np.zeros(len(grams),dtype=np.int64);indices=np.empty(len(grams),dtype=np.int64);values=np.empty(len(grams));newcounts=np.empty(size,dtype=np.int64)
        before=scalar(segments,key,quad,p);delta,length=trial(key,new,grams,counts,lettercounts,cache,quad,mono,affected,sizes,marks,1,indices,values,newcounts);after=scalar(segments,new,quad,p);assert math.isclose(delta,after-before,abs_tol=1e-7)
        assert np.array_equal(cache,oldcache);assert np.array_equal(newcounts,np.bincount(new.repeat(counts),minlength=size))
        for j in range(length):cache[indices[j]]=values[j]
        cached=float(sum(cache))+sum(mono[j,newcounts[j]] for j in range(size));assert math.isclose(cached,after,abs_tol=1e-7)
        assert math.isclose(scalar(segments,key,quad,p),before,abs_tol=1e-9)
        literal=all(__import__('functools').reduce(int.__or__,(MASKS[c] for c,v in enumerate(new) if v==char),0)==ALL for char in set(new.tolist()));assert bool(total(new,LOW,HIGH,size))==literal
        records.append(dict(case=i,kind=i%4,delta=float(delta),before=before,after=after,cached=cached,total=literal,input_sha256=digest(dict(segments=[r.tolist() for r in segments],key=key.tolist(),new=new.tolist(),quad=quad.tolist(),p=p.tolist()))))
    for size in [26,27,29,30]:
        key=initial(size,np.ones(size)/size,102+size);assert total(key,LOW,HIGH,size)
    bad=np.zeros(60,dtype=np.int64);bad[next(c for c,v in enumerate(MASKS) if v!=ALL)]=1;assert not total(bad,LOW,HIGH,2)
    negative=OUT/'preflight_negatives';negative.mkdir();actual=json.loads((OUT/'en_space/actual/input.json').read_text());sources=json.loads((OUT/'en_space/actual/source.json').read_text());negatives=[]
    for kind in ['suffix','mapping']:
        folder=negative/kind;folder.mkdir();data=json.loads(json.dumps(actual))
        if kind=='suffix':data['prefixes'][0].append(sources['classes'][0][len(data['prefixes'][0])])
        else:data['known_mapping']=[0]*60
        save(folder/'input.json',data);r=subprocess.run([sys.executable,'-X','utf8','-B',str(HERE/'worker.py'),str(folder/'input.json')],capture_output=True,text=True,encoding='utf-8',timeout=30)
        assert r.returncode!=0 and not r.stdout.strip() and not (folder/'events.jsonl').exists();(folder/'stderr.txt').write_text(r.stderr,encoding='utf-8');negatives.append(dict(kind=kind,exitcode=r.returncode,input_sha256=sha(folder/'input.json'),stderr_sha256=sha(folder/'stderr.txt'),no_fit_enter=True))
    save(OUT/'preflight.json',dict(status='PASS',seed=20261103102,cases=records,negatives=negatives,preparation_sha256=sha(OUT/'preparation.json'),hashes={f:sha(HERE/f) for f in ['common.py','core.py','structure.py','numerical.py','worker.py','preflight.py']}));print('N102 preflight PASS:128 multi-change deltas/totality and2 actual worker negatives.')
if __name__=='__main__':main()
