"""Independent regex and collision-free context join audit."""
from hashlib import sha256
import json
from pathlib import Path
import re

import numpy as np
from numba import njit

from run import HERE, ROOT, FILES, source, normalize


def repeats(text,n,gap,panel):
    if panel=="E2":
        pattern=r"(?=(.{24}).{11}\1)"
        offset=43
    else:
        pattern=r"(?=(.{%d}).{2}(.{%d}).{4}\1.{2}\2)"%(gap,24-gap)
        offset=38
    result={}
    for match in re.finditer(pattern,text):
        start=match.start()-offset
        if 0<=start<=len(text)-n:
            result[start]="".join(match.groups())
    return result


def rules(rows):
    inverse={}
    for n,eyes in rows.items():
        for t in range(2,len(eyes)):
            inverse.setdefault(tuple(eyes[t-2:t]),[]).append((n,t-2,eyes[t]))
    local={n:[] for n in rows}
    equal=[]
    diff=[]
    for group in inverse.values():
        for i,(a,x,u) in enumerate(group):
            for b,y,v in group[i+1:]:
                if a==b:
                    local[a].append((x,y,u==v))
                else:
                    (equal if u==v else diff).append((x,y) if a=="E1" else (y,x))
    return local,np.array(sorted(equal),np.int64),np.array(sorted(diff),np.int64)


def local(values,fields,size,tests):
    allowed=[]
    base=0
    for a in fields.values():
        starts=np.arange(base,base+max(0,len(a)-size+1),dtype=np.int32)
        for i,j,eq in tests:
            starts=starts[(values[starts+i]==values[starts+j])==eq]
        allowed.append(starts)
        base+=len(a)
    return np.concatenate(allowed)


@njit
def exact_keys(values,starts,indices):
    packed=np.zeros(len(starts),np.uint64)
    for i in range(len(starts)):
        s=starts[i]
        for j in indices:
            packed[i]=packed[i]*np.uint64(32)+np.uint64(values[s+j])
    return packed


@njit
def exact_join(values,one,two,lower,upper,eq,ne):
    n=0
    for i,a in enumerate(one):
        for j in range(lower[i],upper[i]):
            b=two[j]
            good=True
            for x,y in ne:
                if values[a+x]==values[b+y]:
                    good=False
                    break
            if good:
                for x,y in eq:
                    if values[a+x]!=values[b+y]:
                        good=False
                        break
            if good:
                n+=1
    return n


def join(fields,rows):
    full="".join(fields.values())
    inventory={c:i for i,c in enumerate(sorted(set(full)))}
    assert len(inventory)<=32
    values=np.fromiter((inventory[c] for c in full),dtype=np.uint8)
    own,eq,ne=rules(rows)
    a=local(values,fields,len(rows["E1"])-2,own["E1"])
    b=local(values,fields,len(rows["W1"])-2,own["W1"])
    ka=exact_keys(values,a,eq[:12,0])
    kb=exact_keys(values,b,eq[:12,1])
    order=np.argsort(kb)
    right=kb[order]
    lo=np.searchsorted(right,ka,"left")
    hi=np.searchsorted(right,ka,"right")
    return [len(a),len(b)],int(exact_join(values,a,b[order],lo,hi,eq[12:],ne))


def main():
    corpus=ROOT/"data/corpus.json"
    rows=json.loads(corpus.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    result=HERE/"result.json"
    context=HERE/"context_result.json"
    books,ctx=[json.loads(p.read_bytes()) for p in (result,context)]
    for data in (books,ctx):
        assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in data["hashes"].items())
    check={}
    for name in FILES:
        raw=source(name)
        for mode in ("letters","spaces"):
            pool={n:normalize(a,mode) for n,a in raw.items()}
            key=f"{name}_{mode}"
            for gap in (11,12):
                local_domains={n:[repeats(text,len(rows[n])-2,gap,n) for text in pool.values()]
                               for n in ("E2","W1")}
                counts={n:sum(map(len,d)) for n,d in local_domains.items()}
                assert counts==books["source_scan"][f"{key}_{gap}"]["counts"]
                words={n:{w for field in d for w in field.values()} for n,d in local_domains.items()}
                assert not words["E2"]&words["W1"]
            domains,count=join(pool,{n:rows[n] for n in ("E1","W1")})
            assert (domains,count)==(ctx["results"][key]["local"],ctx["results"][key]["pairs"])
            check[key]=count
            print(key,count,flush=True)
    prior=ROOT/"experiments/formulaic_source/result.json"
    fixed={}
    for name,r in json.loads(prior.read_bytes())["sources"].items():
        a,b=rows["E1"],rows["W1"]
        assert a[29:32]==b[29:32]==[81,21,19]
        x=r["selected_passages"]["E1"][30]
        y=r["selected_passages"]["W1"][30]
        assert x!=y
        fixed[name]=dict(context=[81,21,19],conflicting_reads=[["E1",31,x],["W1",31,y]])
    paths=(corpus,result,context,prior,HERE/"run.py",Path(__file__))
    payload=dict(context_pairs=check,frozen_certificate=fixed,
                 hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                         for p in paths})
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
