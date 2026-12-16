"""Exact interval-relaxation counts for fixed-head XGAK opening changes."""
from hashlib import sha256
from itertools import combinations,product
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
GROUPS=(("E1","W1","E2"),("W2","W3"),("E4","W4","E5"))


def intervals(rows,start,end,shared):
    output={(i,j) for i,j in combinations(range(start,end),2)
            if len({a[i]==a[j] for a in rows})>1}
    if shared:
        first=next((i for i in range(start,end) if len({a[i] for a in rows})>1),None)
        if first is not None:
            output.add((first,first))
    return sorted(output)


def solve(start,end,edges):
    # The open gap between consecutive changes must
    # contain no entire conflict interval.
    nodes=list(range(start-1,end+1))
    allowed={a:[b for b in nodes if b>a and
                not any(a<x<=y<b for x,y in edges)] for a in nodes}
    distance={end:0}
    ways={end:1}
    for a in reversed(nodes[:-1]):
        value=min((b!=end)+distance[b] for b in allowed[a])
        distance[a]=value
        ways[a]=sum(ways[b] for b in allowed[a] if (b!=end)+distance[b]==value)
    before={n:0 for n in nodes}
    before[start-1]=1
    for a in nodes[:-1]:
        for b in allowed[a]:
            if (b!=end)+distance[b]==distance[a]:
                before[b]+=before[a]
    total=ways[start-1]
    counts={i:before[i]*ways[i] for i in range(start,end) if before[i]}
    sequence=[]
    a=start-1
    while a!=end:
        a=next(b for b in allowed[a] if (b!=end)+distance[b]==distance[a])
        if a!=end:
            sequence.append(a)
    # Independent greedy disjoint-interval lower bound.
    forced=[]
    for a,b in sorted(edges,key=lambda e:(e[1],e[0])):
        if not forced or a>forced[-1][1]:
            forced.append((a,b))
    assert len(forced)==distance[start-1]==len(sequence)
    assert all(any(a<=i<=b for i in sequence) for a,b in edges)
    return dict(minimum=len(sequence),ways=total,mandatory=[i for i,c in counts.items() if c==total],
                possible=list(counts),witness=sequence,disjoint_intervals=forced)


def tiny():
    for p in product(range(2),repeat=8):
        rows=(p[:4],p[4:])
        for shared in (False,True):
            e=intervals(rows,0,4,shared)
            options=[]
            for m in range(16):
                subset=[i for i in range(4) if m>>i&1]
                if all(any(a<=i<=b for i in subset) for a,b in e):
                    options.append(subset)
            size=min(map(len,options))
            options=[set(s) for s in options if len(s)==size]
            r=solve(0,4,e)
            assert (r["minimum"],r["ways"],r["mandatory"],r["possible"])==(
                size,len(options),sorted(set.intersection(*options)),sorted(set.union(*options)))


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    tiny()
    output=[]
    for group in GROUPS:
        seq=[rows[n] for n in group]
        for start in (0,1):
            for shared in (False,True):
                edges=intervals(seq,start,50,shared)
                result=solve(start,50,edges)
                output.append(dict(group=group,start=start,shared=shared,**result))
                print(group,start,shared,result["minimum"],result["mandatory"],result["witness"])
    paths=(source,HERE/"XGAK_PLAN.md",Path(__file__))
    payload=dict(cases=output,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                    for p in paths})
    (HERE/"xgak_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
