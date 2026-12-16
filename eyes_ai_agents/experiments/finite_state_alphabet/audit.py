"""Verify duals without a numerical solver and replay static readout witnesses."""
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLD=ROOT/"experiments/finite_permutation_state"
sys.path.insert(0,str(OLD))
from run import ties


def audit(record,required,h,capacity):
    sets=[frozenset(a) for a in record.get("requirements",record.get("masks"))]
    assert set(sets)=={a for a in required if not any(a<b for b in required)}
    prices=record["cover_prices"] if capacity else record["dual"]
    z=record.get("capacity_prices",[0]*83)
    assert all(x>=0 for x in prices+z)
    active=[(a,p) for a,p in zip(sets,prices,strict=True) if p]
    # Only positive-cover sets need to be considered.
    # Adding other labels cannot increase net weight.
    unions={frozenset()}
    for a,p in active:
        unions|={a|b for b in unions if len(a|b)<=h}
    maximum=max(sum(p for a,p in active if a<=b)-sum(z[x] for x in b) for b in unions)
    total=sum(prices)-h*sum(z)
    if record.get("status")=="INFEASIBLE_CERTIFIED":
        assert maximum<=0 and total==record["margin"]>0
        return dict(impossible=True,positive_sets=len(active),charged_labels=sum(v>0 for v in z),
                    margin=total)
    denominator=record["denominator"]
    assert maximum<=denominator
    assert (total+denominator-1)//denominator==record["bound"]
    if "supports" in record:
        supports=[frozenset(a) for a in record["supports"]]
        enc=record["encode"]
        assert len(enc)==h and all(len(set(r))==len(supports) for r in enc)
        assert all(a<=set(r[i] for r in enc) for i,a in enumerate(supports))
        assert all(any(a<=b for b in supports) for a in required)
        assert all(len(b)<=h for b in supports)
        assert all(sum(x in b for b in supports)<=h for x in range(83))
    return dict(lower=record["bound"],upper=record.get("size"))


def main():
    src=ROOT/"data/corpus.json"
    rel=ROOT/"experiments/marker_policy_dependence/result.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    w=json.loads(rel.read_bytes())["maximal"]
    output={}
    paths=[src,rel,Path(__file__)]
    for name in ("inventory","capacity"):
        p=HERE/(name+".json")
        result=json.loads(p.read_bytes())
        assert all(sha256((ROOT/x).read_bytes()).hexdigest()==h for x,h in result["hashes"].items())
        checks={}
        for key,r in result["results"].items():
            gap,trim,h=map(int,key.split("_"))
            g=ties(w,gap,bool(trim))
            req={frozenset(rows[n][i] for n,i in a) for a in g}
            req|={frozenset([x]) for x in range(83)}
            checks[key]=audit(r,req,h,name=="capacity")
            print(name,key,checks[key],flush=True)
        output[name]=checks
        paths.append(p)
    payload=dict(results=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
