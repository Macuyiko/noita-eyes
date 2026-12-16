"""Exact zero/one-exception interval checks and disjoint-interval lower bounds."""
import hashlib
import json
from pathlib import Path

import numpy as np
from numba import njit
from class_return_capacity import ROOT,build


@njit
def augment(label,allowed,owner,slot,seen):
    for x in range(83):
        if allowed[label,x] and not seen[x]:
            seen[x]=True
            prev=owner[x]
            if prev<0 or augment(prev,allowed,owner,slot,seen):
                owner[x]=label
                slot[label]=x
                return True
    return False


@njit
def prefix(row,start,trace):
    allowed=np.ones((83,83),np.bool_)
    owner=np.full(83,-1)
    slot=np.full(83,-1)
    seen=np.empty(83,np.bool_)
    for t in range(len(row)-start):
        c=row[start+t]
        for x in range(83):
            allowed[c,x]&=trace[t,x]
        old=slot[c]
        if old>=0 and allowed[c,old]:
            continue
        if old>=0:
            owner[old]=-1
            slot[c]=-1
        seen[:]=False
        if not augment(c,allowed,owner,slot,seen):
            return t
    return len(row)-start


def traces(rows,n):
    traces=np.zeros((n+1,n,83),dtype=bool)
    for exception in range(n+1):
        deck=np.arange(83)
        for t in range(n):
            bank=int(t==exception)
            traces[exception,t,deck[20*bank:20*(bank+1)]]=True
            deck=deck[np.argsort(rows[bank])]
    return traces


@njit
def caps(seq,traces):
    out=np.empty((len(seq),2),np.int64)
    for i in range(len(seq)):
        zero=prefix(seq,i,traces[-1])
        one=zero
        for e in range(min(zero+1,len(seq)-i)):
            one=max(one,prefix(seq,i,traces[e]))
            if one==len(seq)-i:
                break
        out[i,0]=zero
        out[i,1]=one
    return out


def analyze(seq,tr):
    bounds=caps(np.array(seq),tr)
    n=len(seq)
    best=[(0,[]) for _ in range(n+1)]
    for i,(zero,one) in enumerate(bounds):
        for j,gain in ((i+1,0),(i+int(zero)+1,1),(i+int(one)+1,2)):
            if j<=n and best[j][0]<best[i][0]+gain:
                best[j]=(best[i][0]+gain,best[i][1]+([(i+1,j+1,gain)] if gain else []))
    return dict(lower=best[n][0],certificate=best[n][1],opening=bounds[0].tolist())


def plant(rows,classes,rng):
    deck=rng.permutation(83)
    out=[]
    for c in classes:
        h=20*c+rng.integers(20)
        out.append(int(deck[h]))
        deck=deck[np.argsort(rows[c])]
    return out


def joint_upper(panels,tr):
    # All three opening bodies are identical for 24 cells. With a shared
    # entering chart their inputs must coincide until the first split.
    # A one-exception upper bound at each panel forces that exception into
    # this shared prefix whenever the ordinary-only prefix fails there.
    v=[panels[p][1:] for p in ('E1','W1','E2')]
    assert len({tuple(s[:24]) for s in v})==1
    if prefix(np.array(v[0][:24]),0,tr[-1])==24:
        return None
    n=min(map(len,v))
    seq=np.array(v) if len(set(map(len,v)))==1 else np.array([s[:n] for s in v])
    # Flatten by time. For a fixed schedule every panel has the same chart.
    flat=seq.T.flatten()
    found=[]
    for e in range(24):
        count=prefix(flat,0,np.repeat(tr[e,:n],3,axis=0))
        if count>=72:
            found.append((e+1,count//3))
    return found


if __name__=='__main__':
    cp=ROOT/'data/corpus.json'
    data=json.loads(cp.read_text())['full']
    assert sum(map(len,data.values()))==1036
    control=ROOT/'experiments/short_lag_resync_audit/controls.json'
    ctrl=json.loads(control.read_text())
    rows,cls=build(83,[20]*3)
    n=max(map(len,data.values()))-1
    tr=traces(rows,n)
    rng=np.random.default_rng(1407)
    for count in [0,1,2,4,8]:
        for _ in range(8):
            c=np.zeros(60,dtype=int)
            c[rng.choice(60,count,replace=False)]=rng.integers(1,3,count)
            seq=plant(rows,c,rng)
            check=analyze(seq,tr)
            assert check['lower']<=count and (count>1 or check['opening'][count]==60)
    def run(panels):
        return {k:analyze(v[1:],tr) for k,v in panels.items()}
    actual=run(data)
    upper=joint_upper(data,tr)
    print('common prefix trigger raw position and maximum shared length',upper)
    controls=[]
    for sample in ctrl[:4]:
        panels=sample['full']
        if isinstance(panels,list):
            panels=dict(zip(data,panels,strict=True))
        controls.append(dict(seed=sample['seed'],panels=run(panels)))
    result=dict(actual=actual,joint_upper=upper,controls=controls,seed=1407,positive_plants=40,
        coords='raw body [1:end); certificate intervals raw half-open, final field is required number of non-dominant reads',
        key_sha256=hashlib.sha256(json.dumps([cls,rows]).encode()).hexdigest(),retrospective=True)
    me=Path(__file__).resolve()
    result['hashes']={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [cp,control,me,me.with_name('class_return_capacity.py')]}
    me.with_suffix('.json').write_text(json.dumps(result))
    print(actual)
    print('controls',[sum(r['lower'] for r in s['panels'].values()) for s in controls])
