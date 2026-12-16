import itertools
import json
import math
from pathlib import Path

from run import CORPUS,HERE,ROOT,WINDOWS,read,sha


def all_panels(rows,start):
    masks = {p:sum(1<<a for a in set(row[start:])) for p,row in rows.items()}
    result = {}
    for keys in itertools.chain.from_iterable(itertools.combinations(masks,k) for k in range(1,len(masks)+1)):
        mask = 0
        for panel in keys:
            mask |= masks[panel]
        result[keys] = mask
    return masks,result


def parity(perm):
    return sum(a>b for i,a in enumerate(perm) for b in perm[i+1:])%2


def audit_plant(n):
    values = tuple(range(n))
    states = list(itertools.permutations(values))
    for k in range(1,n+1):
        for fixed in itertools.combinations(values,k):
            folds = [p for p in states if all(p[a]==a for a in fixed)]
            positive = sum(parity(p)==0 for p in folds)
            assert len(folds)==math.factorial(n-k)
            assert positive==max(1,math.factorial(n-k)//2)


def main():
    result = HERE/"result.json"
    first = read(result)
    assert all(sha(ROOT/path)==digest for path,digest in first["hashes"].items())
    rows = read(CORPUS)["full"]
    seen = {x for line in rows.values() for x in line[3:]}
    assert len(seen)==83 and all(83%d for d in range(2,10))
    d = 2
    valid = []
    while 2**d-1<=83:
        for q in range(2,83):
            partial = 1
            for _ in range(d-1):
                partial = partial*q+1
            if partial==83:
                valid.append([d,q])
        d += 1
    assert valid==first["projective_integers"]==[[2,82]]
    assert 82%2==0 and 82%41==0 and math.gcd(2,41)==1
    certificates = []
    for record in first["parts"]:
        if record["offset"] is None:
            continue
        p,a,q,b,length = WINDOWS[record["name"]]
        s,t = record["offset"]
        assert record["trim"]<=s<t<=length and t-s==3
        pairs = list(zip(rows[p][a+s:a+t],rows[q][b+s:b+t],strict=True))
        assert sorted(pairs)==list(map(tuple,record["pairs"]))
        fixed = {x for x,y in pairs if x==y}
        assert len(fixed)==2 and any(x!=y for x,y in pairs)
        certificates.append(dict(left=[p,a+s,a+t],right=[q,b+s,b+t],pairs=pairs))
    assert len(certificates)==2 and certificates[0]==certificates[1]
    combined = []
    for item in first["coverage"]:
        masks,subsets = all_panels(rows,item["start"])
        assert {p:m.bit_count() for p,m in masks.items()}==item["per_panel"]
        for w in item["combined"]:
            possible = {k:v.bit_count() for k,v in subsets.items() if len(k)==w["panels"]}
            assert len(possible)==w["examined"]
            assert w["coverage"]==max(possible.values())
            assert set(map(tuple,w["examples"]))=={k for k,v in possible.items() if v==w["coverage"]}
        exact = {}
        for letter,threshold in (("A83",81),("S83",82)):
            successful = [p for p,u in subsets.items() if u.bit_count()>=threshold]
            minimum = min(map(len,successful))
            exact[letter] = dict(minimum=minimum,examples=[p for p in successful if len(p)==minimum])
        combined.append(dict(start=item["start"],joint=exact,
                             absent_W4_E5=[i for i in range(83) if not (masks["W4"]|masks["E5"])>>i&1]))
    for item in combined:
        assert item["joint"]["A83"]["minimum"]==item["joint"]["S83"]["minimum"]==2
        assert item["joint"]["S83"]["examples"]==[("W4","E5")]
    suffix = first["suffix"]
    assert suffix["raw"]==[37,51]
    assert len(set(rows["W1"][37:51]))==suffix["labels"]==10
    assert suffix["A"]==math.prod(range(1,74))//2 and suffix["S"]==math.prod(range(1,74))
    best = max(len(set(row[3:])) for row in rows.values())
    assert best==68
    audit_plant(5)
    audit_plant(6)
    state_info = dict(total_A=math.factorial(83)//2,total_S=math.factorial(83),
        best_panel_A=math.factorial(83-best)//2,best_panel_S=math.factorial(83-best),
        suffix_A_bits=math.log2(suffix["A"]),best_panel_A_bits=math.log2(math.factorial(83-best)//2))
    report = dict(status="PASS",stutter=certificates[0],coupled=combined,
                  exact_state_counts=state_info,hashes={p.name:sha(p) for p in (result,Path(__file__))})
    (HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print(state_info)
    print(combined)


if __name__=="__main__":
    main()
