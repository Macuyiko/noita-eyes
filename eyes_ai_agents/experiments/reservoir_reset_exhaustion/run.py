from collections import Counter,defaultdict
from itertools import combinations
import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
FILES=["data/corpus.json","experiments/release_head_words/hidden.json",
       "experiments/xgak_policy_closure/result.json",
       "experiments/reservoir_reset_exhaustion/PLAN.md","experiments/reservoir_reset_exhaustion/run.py"]


def compile_constraints(rows,groups,available):
    names=list(rows)
    index={}
    records=[]
    prefixes=defaultdict(dict)
    for n in names:
        seen=0
        last={}
        for t,v in enumerate(rows[n]):
            i=len(records)
            index[n,t]=i
            prev=last.get(v)
            seen |= 1<<v
            candidates=tuple(range(i-t+(prev+1 if prev is not None else 0),i))
            records.append((1<<v if prev is None else 0,seen&available,candidates,(n,t+1)))
            prefixes[tuple(rows[n][:t])].setdefault(v,[]).append(i)
            last[v]=t
    equal=[[index[tuple(c)] for c in g] for g in groups]
    distinct=[]
    for branch in prefixes.values():
        equal.extend(g for g in branch.values() if len(g)>1)
        distinct.extend(combinations((g[0] for g in branch.values()),2))
    return records,equal,distinct


def screen(compiled,active):
    records,equal,distinct=compiled
    domains=[0]*len(records)
    releases=[]
    for i,(first,prefix,previous,_) in enumerate(records):
        if first&active:
            domains[i]=first
        else:
            domains[i]=prefix&active
            releases.append((i,previous))
    for sweeps in range(1,len(records)*active.bit_count()+2):
        changed=False
        for i,previous in releases:
            possible=0
            for j in previous:
                possible |= domains[j]
            new=domains[i]&possible
            if not new:
                return ["release",records[i][3],sweeps]
            changed |= new!=domains[i]
            domains[i]=new
        for g in equal:
            common=active
            for i in g:
                common &= domains[i]
            if not common:
                return ["equal",[records[i][3] for i in g],sweeps]
            for i in g:
                changed |= common!=domains[i]
                domains[i]=common
        for a,b in distinct:
            for i,j in ((a,b),(b,a)):
                d=domains[i]
                if d.bit_count()==1 and domains[j]&d:
                    domains[j] ^= d
                    if not domains[j]:
                        return ["distinct",[records[i][3],records[j][3]],sweeps]
                    changed=True
        if not changed:
            return ["open",sweeps]
    raise AssertionError("monotone propagation did not terminate")


def main():
    assert screen(compile_constraints({"a":[0,1,0]},[],1),1)[0]=="open"
    assert screen(compile_constraints({"a":[0,1]},[[("a",0),("a",1)]],3),3)[0]=="equal"
    corpus,hidden,policy=[json.loads((ROOT/p).read_bytes()) for p in FILES[:3]]
    rows={n:corpus["full"][n][1:] for n in corpus["names"]}
    assert sum(map(len,rows.values()))==1027
    results={}
    for p in policy["policies"]:
        name=p["name"]
        if name not in ("full139","P4","P4_data"):
            continue
        possible=sorted(set(range(83))-set(hidden["results"][name]["hidden"]))
        assert len(possible)==14 and 66 in possible
        available=sum(1<<v for v in possible)
        compiled=compile_constraints(rows,p["groups"],available)
        free=[v for v in possible if v!=66]
        cases=[]
        for i in range(1<<len(free)):
            active=(1<<66)|sum(1<<v for j,v in enumerate(free) if i>>j&1)
            cases.append(screen(compiled,active))
        results[name]=dict(free=free,cases=cases)
        print(name,Counter(x[0] for x in cases),flush=True)
    hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,results=results))+"\n")


if __name__=="__main__":
    main()
