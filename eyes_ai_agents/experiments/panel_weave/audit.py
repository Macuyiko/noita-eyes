"""Independently certify the weave counts, code bounds and control replay."""

from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

from run import CORPUS,HERE,P,atlas,sha


def options(rows,cut):
    indexed=[]
    for a in rows:
        b=list(a[cut:])
        indexed.extend([b,list(reversed(b))])
    return indexed


def same_column_graph(sequences):
    adjacency=[set() for _ in sequences]
    for i,row in enumerate(sequences):
        for j in range(i+1,len(sequences)):
            if i//2==j//2:
                continue
            other=sequences[j]
            if not any(row[t]==other[t] for t in range(min(len(row),len(other)))):
                adjacency[i].add(j)
                adjacency[j].add(i)
    return adjacency


def paths(adjacency):
    dp={(1<<(v//2),v):1 for v in range(18)}
    out=[sum(dp.values())]
    for _ in range(1,9):
        next_dp=defaultdict(int)
        for (mask,tail),n in dp.items():
            for v in adjacency[tail]:
                bit=1<<(v//2)
                if not bit&mask:
                    next_dp[mask|bit,v]+=n
        dp=next_dp
        out.append(sum(dp.values()))
    return out


def stream(parts,order):
    cursors=[iter(parts[i]) for i in order]
    result=[]
    while cursors:
        following=[]
        for cursor in cursors:
            symbol=next(cursor,None)
            if symbol is not None:
                result.append(symbol)
                following.append(cursor)
        cursors=following
    return result


def walks(parts,adjacency):
    def prior(tail,used):
        if used==511:
            yield [tail]
        else:
            for v in sorted(adjacency[tail]):
                bit=1<<(v//2)
                if not bit&used:
                    for chain in prior(v,used|bit):
                        yield [*chain,tail]
    for v in range(18):
        for route in prior(v,1<<(v//2)):
            row=stream(parts,route)
            if not any(a==b for a,b in zip(row,row[1:])):
                yield route,row


def exact_targets(block,cut,chart,fit):
    seq=options(block,cut)
    adjacency=same_column_graph(seq)
    assert paths(adjacency)==fit["paths"]
    best=P
    count=0
    forward_only=0
    for route,word in walks(seq,adjacency):
        count+=1
        forward_only+=all(v%2==0 for v in route)
        edges=set(zip(word,word[1:]))
        for ranks in chart:
            width=len({(ranks[y]-ranks[x])%P for x,y in edges})
            best=min(best,width)
    assert count==fit["n_routes"] and best==fit["width"]
    assert forward_only==fit["forward_only"]==0
    key=chart[fit["chart"]]
    word=stream(seq,fit["route"])
    residues={(key[y]-key[x])%P for x,y in zip(word,word[1:])}
    assert len(residues)==best and 0 not in residues
    return count,len(word)


def replay_plant(p,chart):
    fitted=p["fit"]
    assert p["exact_recovery"]
    assert fitted["route"]==p["route"] and fitted["chart"]==p["chart"]
    seq=options(p["rows"],p["cut"])
    a,b=p["evaluation_columns"]
    center=[row[a:b] for row in seq]
    assert len({len(row) for row in center})==1
    assert paths(same_column_graph(center))==fitted["paths"]
    assert sum(1 for _ in walks(center,same_column_graph(center)))==fitted["n_routes"]
    # The global candidates saw no cells in the fixed end guards.
    assert a>=10 and min(map(len,seq))-b>=10
    row=stream(seq,fitted["route"])
    rank=chart[fitted["chart"]]
    inversion={x:i for i,x in enumerate(rank)}
    decoded=[]
    for left,right in zip(row,row[1:]):
        u=(rank[right]-rank[left])%P
        assert inversion[(rank[left]+u)%P]==right and inversion[(rank[right]-u)%P]==left
        decoded.append(u)
    assert p["codes"]==decoded
    training=decoded[9*a:9*b-1]
    assert set(training)==set(p["palette"]) and len(set(training))==fitted["width"]==37
    assert p["reserve_correct"]==len(decoded)-len(training)
    return p["reserve_correct"]


def main():
    report=json.loads((HERE/"result.json").read_bytes())
    assert report["corpus_sha256"]==sha(CORPUS) and report["source_sha256"]==sha(HERE/"run.py")
    assert report["native_sha256"]==sha(HERE/"scan.cpp") and report["binary_sha256"]==sha(HERE/"scan")
    rows=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,rows))==1036
    chart,_=atlas()
    assert report["chart_sha256"]==sha256(json.dumps(chart).encode()).hexdigest()
    controls=[]
    for plant in report["plants"]:
        controls.append(replay_plant(plant,chart))
    assert report["gate"]
    labels=report["labels"]
    alias=[[labels[x] for x in row] for row in rows]
    checked={}
    for tag,fit in report["results"].items():
        kind,cut=tag.split("_")
        count,n=exact_targets(rows if kind=="eyes" else alias,int(cut),chart,fit)
        assert n==1036-9*int(cut)
        key=bytes([*fit["route"]])+bytes(chart[fit["chart"]])
        checked[tag]=dict(routes=count,width=fit["width"],key_sha256=sha256(key).hexdigest())
    evidence=dict(status="PASS",verified_routes=checked,reserve=controls,
                  audit_sha256=sha(Path(__file__)),result_sha256=sha(HERE/"result.json"))
    (HERE/"audit.json").write_text(json.dumps(evidence,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(evidence,indent=2))


if __name__=="__main__":
    main()
