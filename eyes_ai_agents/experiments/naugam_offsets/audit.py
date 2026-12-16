"""Audit offset reflection and independently replay selected graph decisions."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]


def trajectory(position,d,s,k):
    hit=(position-d)%83
    # Explicit list of physically distinct actions on this single card.
    out=set()
    for read in range(k):
        if read==position:
            continue
        new=hit if read==hit else position
        out.add((new+s)%83)
    return out


def independent(rows,start,gap,d,s,k,reset):
    group={}
    if gap:
        for j in range(24):
            for n,p in (("W1",40),("W1",70),("E2",45),("E2",80)):
                group[n,p+j+2*(n=="W1" and j>=gap)]=("tie",j)
        for j in range(2):
            for p in (40,70):
                group["W1",p+gap+j]=("skip",j)
    edges=[]
    first=[]
    domains={}
    for n,seq in rows.items():
        last={}
        for i,x in enumerate(seq[start:],start):
            node=group.get((n,i),(n,i))
            domains[node]=set(range(k))
            if x in last:
                previous,p=last[x]
                edges.append((p,node,i-previous))
            else:
                first.append((x,node,i-start))
            last[x]=i,node
    step=[trajectory(p,d,s,k) for p in range(83)]
    def advance(positions):
        return set().union(*(step[p] for p in positions))

    repeat={}
    for h in range(k):
        p={(h+d+s)%83}
        for lag in range(1,max(a[2] for a in edges)+1):
            repeat[lag,h]=p&set(range(k))
            p=advance(p)
    initial=defaultdict(set)
    if reset:
        tmax=max(t for x,v,t in first)
        for a in range(83):
            positions={a}
            for t in range(tmax+1):
                for h in positions&set(range(k)):
                    initial[t,h].add(a)
                positions=advance(positions)
    changed=True
    while changed:
        changed=False
        for a,b,t in edges:
            if a==b:
                good={h for h in domains[a] if h in repeat[t,h]}
                if not good:
                    return False
                changed |= good!=domains[a]
                domains[a]=good
                continue
            valid=[(h,j) for h in domains[a] for j in repeat[t,h]&domains[b]]
            if not valid:
                return False
            good_a={h for h,j in valid}
            good_b={j for h,j in valid}
            changed |= good_a!=domains[a] or good_b!=domains[b]
            domains[a],domains[b]=good_a,good_b
        if reset:
            options=[set(range(83)) for i in range(83)]
            for x,node,t in first:
                options[x] &= set().union(*(initial[t,h] for h in domains[node]))
                if not options[x]:
                    return False
            matched={}
            def augment(x,seen):
                for p in options[x]-seen:
                    if p in seen:
                        continue
                    seen.add(p)
                    if p not in matched or augment(matched[p],seen):
                        matched[p]=x
                        return True
                return False
            if not all(augment(x,set()) for x in range(83)):
                return False
            for x,node,t in first:
                good={h for h in domains[node] if initial[t,h]&options[x]}
                if not good:
                    return False
                changed |= good!=domains[node]
                domains[node]=good
    return True


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    checks=[]
    for file in ("result.json","reset_result.json"):
        reset=file.startswith("reset")
        result=json.loads((HERE/file).read_bytes())
        assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h for p,h in result["hashes"].items())
        for name,items in result["results"].items():
            outcomes={(r["d"],r["s"]):r["status"]=="open" if reset else r["failed_at"]<0
                      for r in items}
            assert all(outcomes[-d%83,-s%83]==v for (d,s),v in outcomes.items())
            start,gap=int(name[3]),int(name.split("gap")[1])
            pairs=[(33,8),(0,41),(41,0)]
            for verdict in (False,True):
                match=next((p for p,v in outcomes.items() if v==verdict),None)
                if match is not None:
                    pairs.append(match)
            for d,s in set(pairs)&outcomes.keys():
                k=min((d+s)%83,83-(d+s)%83)
                check=independent(rows,start,gap,d,s,k,reset)
                assert check==outcomes[d,s]
                checks.append([file,name,d,s,check])
    print("PASS all offset reflections and",len(checks),"independent set-based decisions")
    paths=(source,Path(__file__),HERE/"result.json",HERE/"reset_result.json")
    payload=dict(checks=checks,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                     for p in paths})
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
