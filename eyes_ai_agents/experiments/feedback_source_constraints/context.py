"""All-offset source join under exact equality and context-inequality rules."""
from hashlib import sha256
import json
from pathlib import Path
from random import Random

import numpy as np
from numba import njit

from run import HERE, ROOT, FILES, normalize, source


def constraints(a,b,same_panel=False):
    same=[]
    diff=[]
    for i in range(2,len(a)):
        for j in range(i+1 if same_panel else 2,len(b)):
            if a[i-2:i]==b[j-2:j]:
                (same if a[i]==b[j] else diff).append((i-2,j-2))
    return np.array(same,np.int64).reshape((-1,2)),np.array(diff,np.int64).reshape((-1,2))


def starts_for(fields,length):
    starts=[]
    base=0
    for label,text in fields.items():
        starts.append(np.arange(base,base+max(0,len(text)-length+1),dtype=np.int32))
        base+=len(text)
    return np.concatenate(starts)


def select(values,starts,rules):
    for eq,choices in zip((True,False),rules):
        for i,j in choices:
            starts=starts[(values[starts+i]==values[starts+j])==eq]
    return starts


@njit
def keys(values,starts,pos):
    out=np.empty(len(starts),np.uint64)
    for i,s in enumerate(starts):
        h=np.uint64(14695981039346656037)
        for p in pos:
            h=(h^np.uint64(values[s+p]))*np.uint64(1099511628211)
        out[i]=h
    return out


@njit
def compare(values,left,right,lo,hi,same,diff):
    count=0
    example=(-1,-1)
    hash_pairs=0
    for i,a in enumerate(left):
        hash_pairs+=hi[i]-lo[i]
        for r in range(lo[i],hi[i]):
            b=right[r]
            ok=True
            for x,y in diff:
                if values[a+x]==values[b+y]:
                    ok=False
                    break
            if not ok:
                continue
            for x,y in same:
                if values[a+x]!=values[b+y]:
                    ok=False
                    break
            if ok:
                if count==0:
                    example=(a,b)
                count+=1
    return count,example,hash_pairs


def screen(fields,a,b):
    text="".join(fields.values())
    values=np.frombuffer(text.encode("utf-32-le"),dtype="<u4")
    left=select(values,starts_for(fields,len(a)-2),constraints(a,a,True))
    right=select(values,starts_for(fields,len(b)-2),constraints(b,b,True))
    same,diff=constraints(a,b)
    keys_a=keys(values,left,same[:,0])
    keys_b=keys(values,right,same[:,1])
    sort=np.argsort(keys_b)
    right=right[sort]
    keys_b=keys_b[sort]
    lo=np.searchsorted(keys_b,keys_a,side="left")
    hi=np.searchsorted(keys_b,keys_a,side="right")
    count,pair,checked=compare(values,left,right,lo,hi,same,diff)
    return dict(pairs=count,hash_candidates=checked,local=[len(left),len(right)],
                sample=list(pair),rules=[len(same),len(diff)])


def plant(a,b):
    rng=Random(50988)
    order=rng.sample(range(83),83)
    inv={u:x for x,u in enumerate(order)}
    seqs={}
    words={}
    seed=rng.sample(range(83),2)
    for n,length in (("E1",len(a)),("W1",len(b))):
        text=("a finite state machine remembers its last two outputs " if n=="E1"
              else "a finite state machine may now start a different path ")
        text=(text*3)[:length-2]
        word=seed.copy()
        for char in text:
            word.append(inv[((" abcdefghijklmnopqrstuvwxyz".index(char))+17*order[word[-1]]+29*order[word[-2]])%83])
        seqs[n]=word
        words[n]=text
    result=screen(words,seqs["E1"],seqs["W1"])
    assert result["pairs"]>=1
    return result


def main():
    src=ROOT/"data/corpus.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    a,b=rows["E1"],rows["W1"]
    calibration=plant(a,b)
    result={}
    for name in FILES:
        fields=source(name)
        for mode in ("letters","spaces"):
            pool={n:normalize(t,mode) for n,t in fields.items()}
            r=screen(pool,a,b)
            result[f"{name}_{mode}"]=r
            print(name,mode,r,flush=True)
    paths=(src,HERE/"CONTEXT_PLAN.md",HERE/"run.py",Path(__file__),
           *(ROOT/p for p in FILES.values()))
    payload=dict(results=result,calibration=calibration,
                 hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest() for p in paths})
    (HERE/"context_result.json").write_text(json.dumps(payload,separators=(",",":"))+"\n")


if __name__=="__main__":
    main()
