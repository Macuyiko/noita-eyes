"""Common-ring linear closure across the seven sparse nonliteral windows."""
import json,hashlib
import numpy as np
from pathlib import Path
from repeat_supported_squares import rows,wins,edge,src,prior
from repeat_rotation_closure import close
here=Path(__file__).parent
sites=sorted({v for i,(*_,n) in enumerate(wins) for j in range(n) for v in edge(i,j)})
ix={v:i+83 for i,v in enumerate(sorted(set(sites)|{(p,t+1) for p,t in sites}))}
C=max(ix.values())+1
def feature(p,t,step):
    row=np.zeros(C,dtype=np.int64);row[rows[p][t]]=1;row[ix[p,t+step]]=-1
    return row
R=np.array([feature(p,t,0) for p,t in sites]);A=np.array([feature(p,t,1) for p,t in sites])
O=np.eye(C,dtype=np.int64)[:83];ids={v:i for i,v in enumerate(sites)}
eq={};weak=set()
for i,(p,t,q,s,n) in enumerate(wins):
    w=rows[p][t:t+n]
    for k,v in enumerate(w):
        l,r=map(ids.get,edge(i,k));eq[i,k]=np.array([m[l]-m[r] for m in (R,A)])
        if w.count(v)>1:weak.add((i,k))
def check(keys):
    return close(np.concatenate([eq[k] for k in sorted(keys)]),R,A,O)
if __name__=="__main__":
    b,c=check(weak);assert c is None
    r,a,o=R@b%83,A@b%83,O@b%83
    failed=[]
    for label in sorted(eq.keys()-weak):
        _,c=close(eq[label]@b%83,r,a,o)
        if c:failed.append([label,c])
    print("extra",len(eq.keys()-weak),failed)
    core=weak|{(1,28)}
    for k in sorted(core):
        if check(core-{k})[1] is not None:core.remove(k)
    print("core",sorted(core),check(core)[1])
    out=dict(weak_count=len(weak),single_checks=len(eq.keys()-weak),single_collisions=failed,
             core=sorted(core),raw_core=[edge(*k) for k in sorted(core)],collision=check(core)[1],
             scope="All seven previously exposed windows, sparse ties only. One common circular card order, free entry phase. Equal input implies equal read head and same rotation. Linear collision sufficient only.")
    files=(Path(__file__),here/"repeat_supported_squares.py",here/"repeat_rotation_closure.py",prior,src)
    out["hashes"]={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
    Path(__file__).with_suffix(".json").write_text(json.dumps(out))
