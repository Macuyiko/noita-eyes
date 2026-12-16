"""Fit two fixed eye groups, check transfer by branch, and certify unavoidable defects."""
import hashlib
import itertools
import json
import math
import os
os.environ["OPENBLAS_NUM_THREADS"]="1"
from pathlib import Path
import numpy as np

corpus=Path(__file__).resolve().parent.parent/"data/corpus.json"
full=json.loads(corpus.read_bytes())["full"]
groups=(("E1","W1","E2"),("W2","E3","W3"),("E4","W4","E5"))

def graph(rows,start=1):
    a=np.zeros((83,83),dtype=np.int64)
    for row in rows:
        for u,v in zip(row[start:],row[start+1:]):
            a[u,v]+=1
            a[v,u]+=1
    return a

def score(a,x):
    return int((a.sum()-x@a@x)//4)

def fit(a,seed):
    rng=np.random.default_rng(seed)
    best=-1
    for _ in range(128):
        x=rng.choice([-1,1],size=len(a))
        field=a@x
        while True:
            gain=x*field
            k=int(np.argmax(gain))
            if gain[k]<=0:break
            x[k]*=-1
            field+=2*x[k]*a[k]
        cut=score(a,x)
        if cut>best:best=cut;partition=x.copy()
    return partition

def certificate(a):
    # Unit vector relaxation supplies a candidate diagonal. Only the exact
    # integer positive-definiteness check below is used to establish a bound.
    rng=np.random.default_rng(1713)
    v=rng.normal(size=(len(a),12));v/=np.linalg.norm(v,axis=1)[:,None]
    for _ in range(200):
        for i in rng.permutation(len(a)):
            field=a[i]@v
            if np.linalg.norm(field):v[i]=-field/np.linalg.norm(field)
    scale=10000
    diag=np.ceil(scale*np.linalg.norm(a@v,axis=1)).astype(np.int64)
    matrix=scale*a+np.diag(diag)
    margin=max(0,2-math.floor(np.linalg.eigvalsh(matrix)[0]))
    diag+=margin
    original=scale*a+np.diag(diag)
    m=original.astype(object).tolist()
    previous=1
    for k in range(len(m)):
        pivot=m[k][k]
        assert pivot>0
        for i in range(k+1,len(m)):
            for j in range(i,len(m)):
                val=(pivot*m[i][j]-m[i][k]*m[k][j])//previous
                m[i][j]=m[j][i]=val
        previous=pivot
    total=int(a.sum()//2)
    def lower(weight,trace):return -(-(2*weight*scale-int(trace))//(4*scale))
    one=[lower(total-int(a[k].sum()),diag.sum()-diag[k]) for k in range(len(a))]
    return dict(scale=scale,diagonal=diag.tolist(),lower=lower(total,diag.sum()),one_exempt_lower=min(one))

def evaluate(rows):
    out={}
    for g,held in enumerate(groups):
        train=[rows[n] for n in rows if n not in held]
        test=[rows[n] for n in held]
        train_graph=graph(train);w=graph(test,37)
        x=fit(train_graph,17130+g)
        # Preserve identities of symbols in the literal common openings with
        # training panels; preserve the held-out group's entire frequency table.
        fixed=set()
        for a,b in itertools.product(train,test):
            for i in range(1,min(len(a),len(b))):
                if a[i]!=b[i]:break
                fixed.add(a[i])
        freq=np.bincount([v for r in test for v in r[1:]],minlength=83)
        buckets=[[i for i in range(83) if i not in fixed and freq[i]==f] for f in set(freq)]
        rng=np.random.default_rng(171300+g)
        control=[]
        for _ in range(2048):
            y=x.copy()
            for ids in buckets:y[ids]=rng.permutation(y[ids])
            control.append(score(w,y))
        hit=score(w,x)
        out["/".join(held)]=dict(opportunities=int(w.sum()//2),hit=hit,train_cut=score(train_graph,x),
                                   at_least=sum(c>=hit for c in control),control_mean=float(np.mean(control)),
                                   control_range=[min(control),max(control)],anchors=sorted(fixed),
                                   chart=np.flatnonzero(x>0).tolist())
    return out

def plant():
    rng=np.random.default_rng(1713)
    groups_of_cards=np.array_split(rng.permutation(83),2)
    rows={}
    for n,r in full.items():
        phase=int(rng.integers(2));row=[r[0]]
        for _ in r[1:]:
            row.append(int(rng.choice(groups_of_cards[phase])))
            phase^=1
        rows[n]=row
    test=evaluate(rows)
    assert all(v["hit"]==v["opportunities"] for v in test.values())
    return test

a=graph(full.values())
x=fit(a,1713)
total=int(a.sum()//2)
out=dict(total=total,feasible_defects=total-score(a,x),partition=np.flatnonzero(x>0).tolist(),
         certificate=certificate(a),transfer=evaluate(full),plant=plant(),
         scope="Nine body streams raw[1,end), no transitions across panels. Held-out scoring uses adjacent starts raw>=37; both training branches use full bodies. Three pre-existing branch groupings. Fully exposed, 128 fixed restarts and 2048 conditional controls per fold. One fixed label chart across panels, phase intended to alternate at each cell; one-exempt bound ignores edges touching that label.")
out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (corpus,Path(__file__))}
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
print(total,out["feasible_defects"],[out["certificate"][k] for k in ("lower","one_exempt_lower")])
print([(k,v["hit"],v["opportunities"],v["control_mean"],v["at_least"]) for k,v in out["transfer"].items()])
