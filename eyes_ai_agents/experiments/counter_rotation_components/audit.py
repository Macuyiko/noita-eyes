"""Independently check common-phase component contradictions and planted traces."""

from hashlib import sha256
from itertools import permutations
import json
from pathlib import Path

from run import CORPUS,HERE,INCLUDED,P,PRIOR,sha,summary


def components(key,initial):
    d,s,k,sign=key
    assert sign==-1
    edges={}
    for phase,displacement in ((initial,0),(1-initial,-s if initial==0 else s)):
        for head in range(k):
            here=(head+displacement)%P
            lower=here if phase==0 else (here-d)%P
            assert lower not in edges
            edges[lower]=phase
    small=[]
    used=set()
    for start in range(P):
        if (start-d)%P in edges:
            continue
        positions=[start]
        pattern=[]
        loc=start
        while loc in edges:
            pattern.append(edges[loc])
            loc=(loc+d)%P
            positions.append(loc)
        assert used.isdisjoint(positions)
        used.update(positions)
        if len(positions) in (2,3):
            small.append((positions,tuple(pattern)))
    assert len(used)==P
    return small


def transitions(pattern):
    # Phase zero reads the low endpoint. Phase one reads the high endpoint.
    return [{i+p:i+1-p for i,p in enumerate(pattern) if p==phase} for phase in (0,1)]


def exact_local(row,labels,pattern,phase):
    state=list(labels)
    rules=transitions(pattern)
    active=set(labels)
    for t,x in enumerate(row):
        if x not in active:
            continue
        i=state.index(x)
        j=rules[(t+phase)%2].get(i)
        if j is None:
            return False
        state[i],state[j]=state[j],state[i]
    return True


def tuples_for(rows,pattern,phase):
    commands=transitions(pattern)
    n=len(pattern)+1
    occur=[[[] for _ in range(P)] for _ in rows]
    for p,row in enumerate(rows):
        for t,x in enumerate(row):
            occur[p][x].append(t)
    positions=[tuple(a[0] if a else 1000 for a in catalog) for catalog in occur]
    present=[set(i for i,a in enumerate(catalog) if a) for catalog in occur]
    pool=list(range(P))
    if len(set(pattern))==1:
        required=pattern[0]^phase
        pool=[i for i in pool if all(all(t%2==required for t in catalog[i]) for catalog in occur)]
    fits=[]
    for labels in permutations(pool,n):
        for p,catalog in enumerate(occur):
            t,index=min((positions[p][x],i) for i,x in enumerate(labels))
            if t==1000:
                continue
            if index not in commands[(phase+t)%2]:
                break
            state=list(labels)
            events=sorted((time,x) for x in labels if x in present[p] for time in catalog[x])
            for time,x in events:
                i=state.index(x)
                j=commands[(time+phase)%2].get(i)
                if j is None:
                    break
                state[i],state[j]=state[j],state[i]
            else:
                continue
            break
        else:
            fits.append(labels)
    return fits


def root_domain(rows,key,start,x):
    d,s,k,_=key
    relevant=set(range(k))
    root=set(range(P))
    for row in rows:
        if x not in row:
            continue
        possible=set(range(P))
        for t in range(len(row)-1,-1,-1):
            step=(start+t)%2
            physical=0 if t%2==0 else (s if start==0 else -s)
            move=d if step==0 else -d
            heads={(h-physical)%P for h in relevant}
            if row[t]==x:
                possible={h for h in heads if (h+move)%P in possible}
            else:
                possible=possible|{(h+move)%P for h in heads&possible}
        root&=possible
    return root


def check_uniform_losses(rows,keys,hits):
    found={}
    checked=0
    for key,h in zip(keys,hits,strict=True):
        for phase in range(2):
            if not (h[0]&(1<<phase)) or h[4]&(1<<phase):
                continue
            reject=False
            allowed={}
            for slots,shape in components(key,phase):
                if (shape,phase) not in found:
                    found[shape,phase]=tuples_for(rows,shape,phase)
                possible=found[shape,phase]
                if not possible:
                    reject=True
                    break
                for labels in possible:
                    for label in labels:
                        if label not in allowed:
                            allowed[label]=root_domain(rows,key,phase,label)
                    if all(i in allowed[x] for i,x in zip(slots,labels,strict=True)):
                        break
                else:
                    reject=True
                    break
            assert reject
            checked+=1
    return checked,{str(k):len(v) for k,v in found.items()}


def verify_plant(p):
    checked=0
    for row,initial in zip(p["rows"],p["phases"],strict=True):
        for loc,shape in components(p["key"],initial):
            labels=[p["root"][i] for i in loc]
            assert exact_local(row[p["first"]:],labels,shape,initial)
            checked+=1
    assert checked>0
    key_hash=sha256(json.dumps([p["root"],p["key"],p["phases"]]).encode()).hexdigest()
    return dict(components=checked,key_sha256=key_hash)


def main():
    report=json.loads((HERE/"result.json").read_bytes())
    data=json.loads(PRIOR.read_bytes())
    inputs=dict(prior=PRIOR,corpus=CORPUS,source=HERE/"run.py",scanner=HERE/"filter.cpp",
                included=INCLUDED,binary=HERE/"filter")
    assert all(sha(path)==report[f"{name}_sha256"] for name,path in inputs.items())
    raw=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,raw))==1036
    result={}
    for s,scope in report["results"].items():
        start=int(s)
        previous=[(k,r) for k,r in zip(data["grid"],data["results"][s]["all"],strict=True)
                  if k[-1]==-1 and (r[2] or r[3]>=0)]
        assert scope["keys"]==[k for k,_ in previous]
        assert len(previous)==len(scope["hits"])
        for (_,prior),candidate in zip(previous,scope["hits"],strict=True):
            assert prior[2]==candidate[0] and (prior[3]>=0)==(candidate[1]>=0)
        assert scope["summary"]==summary(scope["keys"],scope["hits"])
        checked,local=check_uniform_losses([r[start:] for r in raw],scope["keys"],scope["hits"])
        result[s]=dict(common_phase_exclusions=checked,raw_local_labelings=local)
    out=dict(status="PASS",results=result,controls={p["seed"]:verify_plant(p) for p in report["controls"]},
             result_sha256=sha(HERE/"result.json"),audit_sha256=sha(Path(__file__)))
    (HERE/"audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
