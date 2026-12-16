"""Exhaustive direction-partition inventory and exact encoder capacity."""
import hashlib
import json
import random
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations_with_replacement, product
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
ALIGN = ROOT/"experiments/position_affine_update/capacity.json"
CONTROL = ROOT/"experiments/short_lag_resync_audit/controls.json"
PROSE = ROOT/"experiments/english_grimm_source/en_space.txt"
WIDTH = 83
PROFILES = tuple(p for p in product(range(3), repeat=2) if any(p))
SCOPES = ((0,), (0,1), (0,2), (0,1,2))


def sha(data):
    return hashlib.sha256(data).hexdigest()


def bundles():
    result=[]
    for n in range(1,5):
        for grouping in combinations_with_replacement(range(len(PROFILES)),n):
            a,b=map(sum,zip(*(PROFILES[i] for i in grouping)))
            if a>=2 and b>=2 and all(a-PROFILES[i][0]<2 or b-PROFILES[i][1]<2 for i in grouping):
                result.append(tuple(grouping.count(i) for i in range(len(PROFILES))))
    return tuple(result)


PATTERNS=bundles()


def state_map(axis, subset):
    return [(subset >> (x//(5**(2-axis))%5)) & 1 for x in range(WIDTH)]


def roots(rows, states, ties):
    parent=list(range(2*WIDTH))

    def root(x):
        while parent[x]!=x:
            x=parent[x]
        return x

    for a,i,b,j in ties:
        x=states[rows[a][i-1]]*WIDTH+rows[a][i]
        y=states[rows[b][j-1]]*WIDTH+rows[b][j]
        parent[root(y)]=root(x)
    out=defaultdict(list)
    for x in range(2*WIDTH):
        out[root(x)].append(x)
    return sorted(out.values())


def classify(components,states):
    bins=[[] for p in PROFILES]
    for comp in components:
        profile=[0,0]
        for eye in comp:
            bank,raw=divmod(eye,WIDTH)
            profile[bank]=min(2,profile[bank]+(1 if states[raw]==bank else 2))
        bins[PROFILES.index(tuple(profile))].append(comp)
    return bins


@lru_cache(None)
def pack(inventory):
    model=cp_model.CpModel()
    use=[model.new_int_var(0,min(inventory[i]//n for i,n in enumerate(p) if n),str(t))
         for t,p in enumerate(PATTERNS)]
    for i,n in enumerate(inventory):
        model.add(sum(v*pattern[i] for v,pattern in zip(use,PATTERNS,strict=True))<=n)
    model.maximize(sum(use))
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=3
    status=solver.solve(model)
    if status!=cp_model.OPTIMAL:
        return None,[],solver.status_name(status)
    return int(solver.objective_value),[solver.value(x) for x in use],solver.status_name(status)


def predict(rows, states, components, groups):
    owner={x:i for i,group in enumerate(components) for x in group}
    observed=[]
    for entries in groups:
        queries={(states[rows[a][i-1]]*WIDTH+rows[a][i],states[rows[b][j-1]]*WIDTH+rows[b][j])
                 for a,i,b,j in entries}
        queries={tuple(sorted(q)) for q in queries}
        observed.append([sum(owner[a]==owner[b] for a,b in queries),len(queries)])
    return observed


def chart(bins,uses):
    mapping=[0]*(2*WIDTH)
    meaning=0
    for match,n in zip(PATTERNS,uses,strict=True):
        for _ in range(n):
            for i,count in enumerate(match):
                for _ in range(count):
                    for x in bins[i].pop():
                        mapping[x]=meaning
            meaning+=1
    return mapping


def scan(rows,groups):
    inventory={}
    for axis in range(3):
        for subset in range(2,32,2):
            states=state_map(axis,subset)
            record=[]
            for scope in SCOPES:
                comp=roots(rows,states,[t for g in scope for t in groups[g]])
                bins=classify(comp,states)
                counts=tuple(map(len,bins))
                maximum,packed,status=pack(counts)
                record.append(dict(capacity=maximum, inventory=counts, packing=packed,status=status))
                if scope==SCOPES[0]:
                    predictions=predict(rows,states,comp,groups[1:])
            inventory[f"{axis}-{subset}"]=dict(partition=[axis,subset],scopes=record,
                                               predictions=predictions)
    assert len(inventory)==45
    maxima=[]
    for scope in range(4):
        top=max(r["scopes"][scope]["capacity"] for r in inventory.values())
        best=[k for k,v in inventory.items() if v["scopes"][scope]["capacity"]==top]
        maxima.append(dict(maximum=top,partitions=best))
    best=inventory[maxima[-1]["partitions"][0]]
    states=state_map(*best["partition"])
    all_ties=sum(groups,[])
    meaning=chart(classify(roots(rows,states,all_ties),states),best["scopes"][-1]["packing"])
    key={"partition":best["partition"],"chart":meaning}
    encoded,code_counts=decode(rows,key)
    return dict(rows=rows,settings=inventory,maxima=maxima,witness=key,
                witness_observed=code_counts,witness_sha256=sha(json.dumps(key,sort_keys=True).encode()),
                decoded_sha256=sha(bytes(sum(encoded,[]))))


def decode(rows,key):
    states=state_map(*key["partition"])
    output=[]
    for panel in rows:
        bit=0
        codes=[]
        for x in panel:
            codes.append(key["chart"][bit*WIDTH+x])
            bit=states[x]
        output.append(codes)
    return output,len(set(sum(output,[])))


def plant(text,lengths,offset,seed,partition,groups):
    rng=random.Random(seed)
    states=state_map(*partition)
    pairs=[]
    for _ in range(2):
        table=[*range(27),*range(27),*(rng.randrange(27) for _ in range(WIDTH-54))]
        rng.shuffle(table)
        pairs.extend(table)
    alphabet=sorted(set(text))
    rows=[]
    for n in lengths:
        rows.append([alphabet.index(c) for c in text[offset:offset+n]])
        offset+=n
    for g in groups:
        for a,i,b,j in g:
            rows[b][j]=rows[a][i]
    observed=len(set(sum(rows,[])))
    out=[]
    for row in rows:
        bit=0
        prev=-1
        raw=[]
        for c in row:
            x=rng.choice([i for i in range(WIDTH) if i!=prev and pairs[bit*WIDTH+i]==c])
            raw.append(x)
            bit,prev=states[x],x
        out.append(raw)
    key={"partition":partition,"chart":pairs}
    assert decode(out,key)[0]==rows
    return out,dict(key=key,meaning=rows,observed=observed,
                    key_sha256=sha(json.dumps(key,sort_keys=True).encode()),seed=seed)


def main():
    original=json.loads(CORPUS.read_bytes())
    names=original["names"]
    eye=[original["full"][n] for n in names]
    assert list(map(len,eye))==[99,103,118,102,137,124,119,120,114]
    groups=json.loads(ALIGN.read_bytes())["links"]
    assert list(map(len,groups))==[85,33,60]
    assert all(i>1 and j>1 for links in groups for a,i,b,j in links)
    text=" ".join(PROSE.read_text(encoding="utf-8").upper().split())
    controls=json.loads(CONTROL.read_bytes())[:2]
    shapes={"eyes":eye,**{f"euler-{k['seed']}":[k["full"][n] for n in names] for k in controls}}
    planted={}
    for i,part in enumerate(([0,10],[2,24])):
        raw,truth=plant(text,list(map(len,eye)),291_000+20_000*i,113700+i,part,groups)
        shapes[f"plant-{i}"]=raw
        planted[f"plant-{i}"]=truth
    results={}
    for label,rows in shapes.items():
        data=scan(rows,groups)
        if label in planted:
            data["truth"]=planted[label]
        results[label]=data
        print(label,[(c["maximum"],len(c["partitions"])) for c in data["maxima"]],flush=True)
    source=(CORPUS,ALIGN,CONTROL,PROSE,Path(__file__))
    out=dict(patterns=PATTERNS,profiles=PROFILES,links=groups,results=results,
             hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in source})
    (HERE/"result.json").write_text(json.dumps(out,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
