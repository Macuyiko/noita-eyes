"""Repeat the rank gate modulo checked duplicate header descriptions."""
import json
from itertools import groupby

from run import HERE, CONTROLS, atlas, variants, transfer, sha


def locations(rows,starts,cut):
    seen=set()
    kept=[]
    for row,start in zip(rows,starts,strict=True):
        fresh=[]
        for t in range(max(31,start+1),len(row)):
            prefix=bytes(row[cut:t+1])
            fresh.append(prefix not in seen)
            seen.add(prefix)
        kept.append(fresh)
    return kept


def rank(rows,charts):
    classes=[]
    for _,members in groupby(variants(rows,charts),key=lambda o:o[:2]):
        a,b=members
        _,_,_,codes0,starts0=a
        _,_,_,codes1,starts1=b
        alias=(starts0==starts1 and codes0==codes1 and
               locations(rows,starts0,0)==locations(rows,starts1,1))
        for row in ([a] if alias else [a,b]):
            i,m,c,codes,starts=row
            s,v=transfer(rows,codes,starts,c)
            classes.append(dict(key=[i,m,c],other_cut=1 if alias else None,score=s,transfer=v))
    ordered=sorted(classes,key=lambda e:(-e["score"],e["key"]))
    return dict(classes=len(classes),finalists=ordered[:16],ties=sum(e["score"]==ordered[0]["score"] for e in ordered))


def main():
    producer=(HERE/"result.json").read_bytes()
    prior=json.loads(producer)
    charts,_=atlas()
    results={}
    for name,case in prior["cases"].items():
        raw=case["rows"]
        result=rank(raw,charts)
        result["true_key"]=case["key"]
        results[name]=result
    assert len(results)==2
    gate=all(e["ties"]==1 and e["finalists"][0]["key"][:2]==e["true_key"][:2] and
             e["true_key"][2] in (e["finalists"][0]["key"][2],e["finalists"][0]["other_cut"])
             for e in results.values())
    if gate:
        results["eyes"]=rank(prior["target"],charts)
        fixtures=json.loads(CONTROLS.read_bytes())[:4]
        assert [f["seed"] for f in fixtures]==list(range(770000,770004))
        for f in fixtures:
            rows=[f["full"][n] for n in ("E1","W1","E2","W2","E3","W3","E4","W4","E5")]
            results[f"control-{f['seed']}"]=rank(rows,charts)
    for name,data in results.items():
        print(name,data["classes"],data["ties"],data["finalists"][0],flush=True)
    output=dict(gate=gate,original_sha256=sha(producer),cases=results,
                producer_sha256=sha((HERE/"quotient.py").read_bytes()))
    (HERE/"quotient.json").write_text(json.dumps(output,indent=2),encoding="utf-8")


if __name__=="__main__":
    main()
