"""Hitting sets for linear collisions in the five full candidate alignments."""
from paperclip_three_distances import WINDOWS,CORPUS
from pathlib import Path
from hashlib import sha256
from collections import Counter
import json,time,random
from pysat.examples.rc2 import RC2
from pysat.formula import WCNF

def setup(data):
    weak={};optional={}
    for name,(k,i,l,j,n) in WINDOWS.items():
        pairs=Counter(zip(data[k][i:i+n],data[l][j:j+n]))
        for t in range(n):
            key=name,t
            pair=data[k][i+t],data[l][j+t]
            (weak if pairs[pair]>1 else optional)[key]=((k,i+t),(l,j+t))
    return weak,optional

def system(data,pairs):
    index={}
    def phase(k,i):return index.setdefault((k,i),83+len(index))
    def row(seq):
        r={}
        for c,v in seq:r[c]=(r.get(c,0)+v)%83
        return {k:v for k,v in r.items() if v}
    eq={}
    for key,((a,i),(b,j)) in pairs.items():
        eq[key]=[row([(phase(a,i+t),1),(phase(b,j+t),-1),(data[a][i],-1),(data[b][j],1)]) for t in range(2)]
    return eq

def collision(eq,active):
    piv={}
    def reduce(r,s):
        while r:
            x=max(r)
            if x not in piv:break
            p,t=piv[x];q=r[x]
            for k,v in p.items():
                a=(r.get(k,0)-v*q)%83
                if a:r[k]=a
                else:r.pop(k,None)
            s|=t
        return r,s
    for key in active:
        for initial in eq[key]:
            r,s=reduce(initial.copy(),{key})
            if r:
                x=max(r);iv=pow(r[x],-1,83)
                piv[x]=({k:(v*iv)%83 for k,v in r.items()},s)
    # Fully expand label expressions in the free columns.
    seen={};basis={}
    for i in range(83):
        if i not in piv:
            r,s={i:1},set()
        else:
            p,src=piv[i];r={};s=src.copy()
            for k,v in p.items():
                if k==i:continue
                z,t=basis[k];s|=t
                for a,b in z.items():r[a]=(r.get(a,0)-v*b)%83
            r={k:v for k,v in r.items() if v}
        basis[i]=r,s
        key=tuple(sorted(r.items()))
        if key in seen:
            j=seen[key]
            return (j,i),s|basis[j][1]
        seen[key]=i
    return None

def analyze(data,hard,opt,deadline):
    eq=system(data,hard|opt)
    labels=list(opt)
    assert not collision(eq,hard)
    clauses=[]
    with RC2(WCNF()) as rc:
        for i in range(len(labels)):rc.add_clause([-i-1],weight=1)
        return loop(rc,eq,labels,clauses,hard,deadline)

def loop(rc,eq,labels,clauses,hard,deadline):
    while True:
        if time.monotonic()>deadline or len(clauses)>=2600:break
        if clauses:rc.add_clause(clauses[-1])
        answer=rc.compute()
        drop={labels[i-1] for i in answer if 0<i<=len(labels)}
        if len(drop)>=16:break
        r=collision(eq,[*hard,*[k for k in labels if k not in drop]])
        if not r:break
        core=r[1]-hard.keys()
        for x in sorted(core):
            if collision(eq,[*hard,*sorted(core-{x})]):core.remove(x)
        assert core
        clauses.append([i+1 for i,k in enumerate(labels) if k in core])
        if len(clauses)%100==0:print(len(clauses),len(drop),flush=True)
    return dict(lower=len(drop),cores=[[labels[i-1] for i in c] for c in clauses])

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    weak,opt=setup(data)
    assert len(weak)==60 and len(opt)==94
    rng=random.Random(2092)
    for _ in range(24):
        deck=rng.sample(range(83),83)
        rates=[rng.randrange(83) for _ in range(37)]
        plant={};pairs={};last={}
        for k,row in data.items():
            pos=rng.randrange(83);plant[k]=[0]
            for i in range(1,len(row)):
                h=rng.randrange(37)
                plant[k].append(deck[(pos+h)%83])
                if h in last:pairs[len(pairs)]=last[h],(k,i)
                last[h]=(k,i)
                pos=(pos+rates[h])%83
        assert not collision(system(plant,pairs),pairs)
    result=analyze(data,weak,opt,time.monotonic()+300)
    print(result['lower'],len(result['cores']))
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(seed=2092,controls=24,coordinates='raw zero-based header-inclusive, offsets relative to named windows',windows=WINDOWS,result=result,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,CORPUS,p.with_name('paperclip_three_distances.py')]}),indent=1))
if __name__=='__main__':main()
