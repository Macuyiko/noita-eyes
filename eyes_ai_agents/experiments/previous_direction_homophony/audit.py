"""Independent graph and exact packing audit using rational upper certificates."""
import hashlib
import json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, linprog, milp


HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
Q=83
PATTERN_PROFILES=((0,1),(0,2),(1,0),(1,1),(1,2),(2,0),(2,1),(2,2))


def sha(x):
    return hashlib.sha256(x).hexdigest()


def state_map(partition):
    digit,bits=partition
    return [int(np.base_repr(x,base=5).zfill(3)[digit]) in
            {y for y in range(1,5) if 2**y & bits} for x in range(Q)]


def tokens(rows,states):
    return [[Q*states[before]+value if i else value for i,(before,value) in
             enumerate(zip([0]+row,row))] for row in rows]


def graph(parts,data,scope):
    components=[{j} for j in range(2*Q)]
    for g in scope:
        for a,i,b,j in parts[g]:
            x,y=data[a][i],data[b][j]
            same=next(c for c in components if x in c)
            other=next(c for c in components if y in c)
            if same is not other:
                components.remove(other)
                same.update(other)
    return components


def inventory(components,states):
    counts=Counter()
    for c in components:
        profile=[]
        for s in (0,1):
            eyes={v%Q for v in c if v//Q==s}
            if len(eyes)>1 or any(states[x]!=s for x in eyes):
                profile.append(2)
            else:
                profile.append(len(eyes))
        counts[tuple(profile)]+=1
    return tuple(counts[p] for p in PATTERN_PROFILES)


def patterns():
    for mult in product(range(3),repeat=8):
        if sum(mult)>4:
            continue
        bank=[sum(n*p[s] for n,p in zip(mult,PATTERN_PROFILES,strict=True)) for s in (0,1)]
        if min(bank)<2:
            continue
        if any(n and min(bank[s]-p[s] for s in (0,1))>=2
               for n,p in zip(mult,PATTERN_PROFILES,strict=True)):
            continue
        yield mult


PATTERNS=list(patterns())
MATRIX=np.array(PATTERNS,dtype=np.float64).T
OBJECTIVE=-np.ones(len(PATTERNS),dtype=np.float64)


@lru_cache(None)
def prove(cap,qty):
    relaxation=linprog(OBJECTIVE,A_ub=MATRIX,b_ub=qty,bounds=(0,None),method="highs")
    assert relaxation.success
    dual=tuple(Fraction(float(-x)).limit_denominator(10_000) for x in relaxation.ineqlin.marginals)
    valid=min(dual)>=0 and all(sum(n*c for n,c in zip(p,dual,strict=True))>=1 for p in PATTERNS)
    upper=sum(n*c for n,c in zip(qty,dual,strict=True))
    if valid and upper<cap+1:
        return ["rational",[[c.numerator,c.denominator] for c in dual]]
    integral=milp(OBJECTIVE,integrality=np.ones(len(PATTERNS)),bounds=Bounds(0,np.inf),
                  constraints=LinearConstraint(MATRIX, -np.inf, qty))
    assert integral.status==0 and round(-integral.fun)==cap and round(-integral.mip_dual_bound)==cap
    return ["independent_milp",integral.mip_node_count]


def walk(rows,key):
    states=state_map(key["partition"])
    chart=key["chart"]
    all_meanings=set(chart)
    assert all_meanings==set(range(max(all_meanings)+1))
    for prev in range(Q):
        bank=states[prev]
        assert {chart[Q*bank+x] for x in range(Q) if x!=prev}==all_meanings
    for s in (0,1):
        assert set(chart[s*Q:(s+1)*Q])==all_meanings
    selected=tokens(rows,states)
    out=[[chart[i] for i in r] for r in selected]
    for r,seq in zip(rows,out,strict=True):
        bank=0
        previous=-1
        for x,c in zip(r,seq,strict=True):
            valid=[y for y in range(Q) if y!=previous and chart[Q*bank+y]==c]
            assert x in valid
            bank,previous=states[x],x
    return out


def main():
    payload=(HERE/"result.json").read_bytes()
    result=json.loads(payload)
    for path,digest in result["hashes"].items():
        assert sha((ROOT/path).read_bytes())==digest
    assert set(map(tuple,result["patterns"]))==set(PATTERNS)
    assert tuple(map(tuple,result["profiles"]))==PATTERN_PROFILES
    db=json.loads((ROOT/"data/corpus.json").read_bytes())
    names=db["names"]
    original=[db["full"][n] for n in names]
    assert sum(map(len,original))==1036
    protected=json.loads((ROOT/"experiments/short_lag_resync_audit/controls.json").read_bytes())[:2]
    aligned=result["links"]
    refs={}
    ablations={}
    for name,case in result["results"].items():
        rows=case["rows"]
        assert list(map(len,rows))==list(map(len,original))
        if name=="eyes":
            assert rows==original
        elif name.startswith("euler"):
            assert rows==next([p["full"][n] for n in names] for p in protected
                              if str(p["seed"])==name.split("-")[-1])
            for a,b in zip(rows,original,strict=True):
                assert a[:4]==b[:4] and a[-1]==b[-1]
                assert Counter(zip(a,a[1:]))==Counter(zip(b,b[1:]))
        for key,label in (("witness","witness_sha256"),):
            assert sha(json.dumps(case[key],sort_keys=True).encode())==case[label]
        out=walk(rows,case["witness"])
        assert sha(bytes(sum(out,[])))==case["decoded_sha256"]
        assert len(set(sum(out,[])))==case["witness_observed"]
        assert len(set(case["witness"]["chart"]))==case["maxima"][3]["maximum"]
        assert all(out[a][i]==out[b][j] for group in aligned for a,i,b,j in group)
        if "truth" in case:
            truth=case["truth"]
            assert sha(json.dumps(truth["key"],sort_keys=True).encode())==truth["key_sha256"]
            assert walk(rows,truth["key"])==truth["meaning"]
            assert len(set(truth["key"]["chart"]))==27
            assert len(set(sum(truth["meaning"],[])))==truth["observed"]
            assert case["settings"]["-".join(map(str,truth["key"]["partition"]))]["scopes"][3]["capacity"]>=27
        assert set(case["settings"])=={f"{axis}-{s}" for axis in range(3) for s in range(2,32,2)}
        all_scopes=[[],[],[],[]]
        counts_scopes=[[],[],[],[]]
        for k,candidate in case["settings"].items():
            states=state_map(candidate["partition"])
            coded=tokens(rows,states)
            assert k=="-".join(map(str,candidate["partition"]))
            for s,scope in enumerate(((0,),(0,1),(0,2),(0,1,2))):
                comp=graph(aligned,coded,scope)
                qty=inventory(comp,states)
                record=candidate["scopes"][s]
                assert list(qty)==record["inventory"] and record["status"]=="OPTIMAL"
                uses=record["packing"]
                cap=record["capacity"]
                assert sum(uses)==cap and all(v>=0 for v in uses)
                assert all(sum(n*p[i] for n,p in zip(uses,result["patterns"],strict=True))<=q
                           for i,q in enumerate(qty))
                refs[f"{name}:{k}:{s}"]=prove(cap,qty)
                all_scopes[s].append((k,cap))
                only_zero=sum(n for (a,b),n in zip(PATTERN_PROFILES,qty) if a and not b)
                only_one=sum(n for (a,b),n in zip(PATTERN_PROFILES,qty) if b and not a)
                both=sum(qty)-only_zero-only_one
                counts_scopes[s].append((both+min(only_zero,only_one),sum(qty)))
                if s==0:
                    sets=[{tuple(sorted((coded[a][i],coded[b][j]))) for a,i,b,j in items}
                          for items in aligned[1:]]
                    actual=[[sum(any(x in c and y in c for c in comp) for x,y in pairs),len(pairs)]
                            for pairs in sets]
                    assert actual==candidate["predictions"]
            assert all(r[i] != r[i+1] for r in rows for i in range(len(r)-1))
        for scope,values in enumerate(all_scopes):
            upper=max(n for _,n in values)
            assert case["maxima"][scope]==dict(maximum=upper,partitions=[k for k,n in values if n==upper])
        ablations[name]=[list(map(max,zip(*scope))) for scope in counts_scopes]
    checks=Counter(v[0] for v in refs.values())
    receipt=dict(status="PASS",result_sha256=sha(payload),audit_sha256=sha(Path(__file__).read_bytes()),
                 bound_checks=dict(checks),ablations=ablations,certificates=refs)
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(dict(checks))


if __name__=="__main__":
    main()
