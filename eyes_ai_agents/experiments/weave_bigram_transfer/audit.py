"""Recalculate rank selection and band scores from literal iteration."""

from collections import Counter
from hashlib import sha256
from itertools import zip_longest
import json
from pathlib import Path
import re

from run import CORPUS,HERE,PROSE,P,PAD,VALIDATE,atlas,sha


def lanes(rows,cut):
    oriented=[]
    for row in rows:
        retained=list(row[cut:])
        oriented.extend([retained,list(reversed(retained))])
    return oriented


def emit(parts,route):
    return [value for row in zip_longest(*(parts[v] for v in route))
            for value in row if value is not None]


def literal_parts(rows,cut,route):
    parts=lanes(rows,cut)
    observations = emit(parts,route)
    spans=emit([[min(t,len(p)-t-1) for t in range(len(p))] for p in parts],route)
    start=9*PAD
    stop=9*(min(map(len,parts))-PAD)
    assert all(x>=PAD for x in spans[start:stop])
    records=[[],[],[]]
    for i,b in enumerate(zip(observations,observations[1:],observations[2:])):
        distances=spans[i:i+3]
        if start<=i and i+2<stop:
            records[0].append(b)
        elif all(d<VALIDATE for d in distances):
            records[1].append(b)
        elif all(VALIDATE<=d<PAD for d in distances):
            records[2].append(b)
    return records


def literal_scores(record,q):
    counts=Counter()
    literal=Counter()
    train=0
    for a,b,c in record[0]:
        u=((q[b]-q[a])%P,(q[c]-q[b])%P)
        train+=counts[u]-literal[a,b,c]
        counts[u]+=1
        literal[a,b,c]+=1
    scores=[train]
    for values in record[1:]:
        matches=0
        for a,b,c in values:
            d=((q[b]-q[a])%P,(q[c]-q[b])%P)
            matches+=counts[d]-literal[a,b,c]
        scores.append(matches)
    return scores


def check_table(rows,cut,charts,fit):
    total=0
    options=lanes(rows,cut)
    report=fit["kept"]
    assert len(report)==32 and len({(x["enumeration_index"],x["chart"]) for x in report})==32
    assert report==sorted(report,key=lambda r:(-r["validation"],-r["training"],r["enumeration_index"],r["chart"]))
    for k in report:
        route=k["route"]
        assert sorted(index//2 for index in route)==list(range(9))
        word=emit(options,route)
        assert all(a!=b for a,b in zip(word,word[1:]))
        blocks=literal_parts(rows,cut,route)
        assert [len(block) for block in blocks]==k["triple_counts"]
        q=charts[k["chart"]]
        assert literal_scores(blocks,q)==[k["training"],k["validation"],k["reserve"]]
        total+=1
    return total


def routes_for_target(rows,cut):
    options=lanes(rows,cut)
    graph=[[] for _ in options]
    for i,x in enumerate(options):
        for j,y in enumerate(options):
            if i//2!=j//2 and not any(a==b for a,b in zip(x,y)):
                graph[i].append(j)

    def advance(prefix,used):
        if len(used)==9:
            w=emit(options,prefix)
            if not any(a==b for a,b in zip(w,w[1:])):
                yield prefix
            return
        for j in graph[prefix[-1]]:
            if j//2 not in used:
                yield from advance(prefix+[j],used|{j//2})

    return [p for i in range(18) for p in advance([i],{i//2})]


def recheck_ranking(rows,cut,fit,charts):
    options=lanes(rows,cut)
    routes=routes_for_target(rows,cut)
    assert len(routes)==fit["route_count"]
    ratings=[]
    for i,path in enumerate(routes):
        discovery=literal_parts(rows,cut,path)[0]
        raw=Counter(discovery)
        forced=sum(v*(v-1)//2 for v in raw.values())
        for j,q in enumerate(charts):
            c=Counter()
            score=-forced
            for (x,y,z),w in raw.items():
                pair=((q[y]-q[x])%P,(q[z]-q[y])%P)
                score+=w*c[pair]+w*(w-1)//2
                c[pair]+=w
            ratings.append((-score,i,j))
    expected=[(-r["training"],r["enumeration_index"],r["chart"]) for r in fit["kept"]]
    assert sorted(ratings)[:32]==sorted(expected)
    assert all(routes[r["enumeration_index"]]==r["route"] for r in fit["kept"])
    return len(ratings)


def main():
    result=json.loads((HERE/"result.json").read_bytes())
    pinned={"corpus":CORPUS,"prose":PROSE,"source":HERE/"run.py","native":HERE/"rank.cpp","binary":HERE/"rank"}
    assert all(result[f"{name}_sha256"]==sha(path) for name,path in pinned.items())
    rows=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,rows))==1036
    charts,_=atlas()
    checked=0
    controls=[]
    prose=re.sub("[^a-z ]+"," ",PROSE.read_text(encoding="utf-8").lower())
    for p in result["controls"]:
        checked+=check_table(p["rows"],p["cut"],charts,p["fit"])
        win=p["fit"]["kept"][0]
        assert p["recovered"] and p["unique_validation"]
        assert win["route"]==p["route"] and win["chart"]==p["chart"]
        assert win["validation"]>p["fit"]["kept"][1]["validation"]
        word=emit(lanes(p["rows"],p["cut"]),p["route"])
        q=charts[p["chart"]]
        codes=[(q[b]-q[a])%P for a,b in zip(word,word[1:])]
        assert codes==p["truth"]
        decoder={u:c for c,nums in p["alphabet"].items() for u in nums}
        assert sorted(decoder)==list(range(1,P))
        assert "".join(decoder[u] for u in codes)==prose[p["offset"]:p["offset"]+len(codes)]
        key=bytes(win["route"])+bytes(q)
        controls.append(dict(seed=p["seed"],exact_codes=len(codes),reserve_score=win["reserve"],
                             key_sha256=sha256(key).hexdigest()))
    assert result["gate"]
    exact=0
    frozen={}
    for tag,p in result["results"].items():
        label,cut=tag.split("_")
        cut=int(cut)
        if label=="eyes":
            data=rows
            exact+=recheck_ranking(data,cut,p,charts)
        else:
            permutation=result["permutations"][label]
            assert sorted(permutation)==list(range(P))
            data=[[permutation[x] for x in r] for r in rows]
        checked+=check_table(data,cut,charts,p)
        win=p["kept"][0]
        frozen[tag]=sha256(bytes(win["route"])+bytes(charts[win["chart"]])).hexdigest()
    assert len(result["results"])==15
    comparisons={}
    for cut in (0,1,3):
        eyes=result["results"][f"eyes_{cut}"]["kept"][0]["reserve"]
        null=[result["results"][f"{seed}_{cut}"]["kept"][0]["reserve"] for seed in result["permutations"]]
        assert eyes<=max(null)
        comparisons[cut]=dict(eyes=eyes,controls=null)
    receipt=dict(status="PASS",shortlist_checks=checked,full_eyes_ranking_checks=exact,
                 comparisons=comparisons,controls=controls,frozen_key_sha256=frozen,
                 result_sha256=sha(HERE/"result.json"),audit_sha256=sha(Path(__file__)))
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(receipt,indent=2))


if __name__=="__main__":
    main()
