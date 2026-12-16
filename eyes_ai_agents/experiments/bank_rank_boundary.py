"""Prefix boundary and dependence on individual repeat windows for projected ranks."""
import hashlib
import itertools
import json
from pathlib import Path
from bank_rank_core import run,rows,wins,edge,src,prior
here=Path(__file__).parent
sets=[]
for i,(p,t,q,s,n) in enumerate(wins):
    w=rows[p][t:t+n];sets.append([edge(i,j) for j,c in enumerate(w) if w.count(c)>1])
def check(indices,n,limit=250000):
    links=[e for i in indices for e in sets[i]]
    return run(rows,links,83,n,limit)
if __name__=="__main__":
    notes=[];indices=list(range(7))
    lo,hi=0,45
    r=check(indices,hi);assert r["result"]=="False"
    notes.append(dict(windows=indices.copy(),**r))
    while hi-lo>1:
        mid=(lo+hi)//2;r=check(indices,mid)
        notes.append(dict(windows=indices.copy(),**r))
        if r["result"]=="False":hi=mid
        elif r["result"]=="True":lo=mid
        else:break
    print("weak boundary",lo,hi,flush=True)
    for i in list(indices):
        trial=[j for j in indices if j!=i];r=check(trial,hi,40000)
        notes.append(dict(windows=trial,**r))
        print("drop",i,r["result"],flush=True)
        if r["result"]=="False":indices=trial
    path=Path(__file__);files=(src,prior,path,here/"bank_rank_core.py",here/"bank_rank_conflicts.py")
    path.with_suffix(".json").write_text(json.dumps(dict(prefix=[lo,hi],windows=indices,results=notes,scope="Common body reset, occupied ring alone advances, structurally no doubles. Prefix length counts cells from raw1. Each imposed window uses only offsets whose ciphertext repeats within it; these windows were previously exposed.",hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in files})))
