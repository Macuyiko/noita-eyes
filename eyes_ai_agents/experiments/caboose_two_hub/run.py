"""Enumerate two-bank Caboose routes with actual between-copy chronology."""
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
from random import Random

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
START={"E2":45,"W1":40}
END={"E2":104,"W1":96}
COPY={"E2":(45,80),"W1":(40,70)}


def tie_columns(gap):
    groups=[]
    for k in range(24):
        groups.append([(n,s+k+2*(n=="W1" and k>=gap))
                       for n in COPY for s in COPY[n]])
    groups.extend([[("W1",s+k) for s in COPY["W1"]] for k in (gap,gap+1)])
    return groups


def parent_map(items, groups):
    parent={v:v for v in items}
    def find(x):
        while x!=parent[x]:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    for g in groups:
        a,*rest=g
        for b in rest:
            parent[find(b)]=find(a)
    return {v:find(v) for v in parent}


def replay_check(events,ties):
    """Replay anonymous cards in one bank after imposing necessary head ties."""
    last={}
    forced=[]
    for i,(k,eye) in enumerate(events):
        if eye in last:
            r=last[eye]+1
            if r==i:
                return False
            forced.append((events[r][0],k))
        last[eye]=i
    heads=parent_map((k for k,e in events),[*forced,*ties])
    deck={}
    owner={}
    source={}
    hub=-1
    for k,eye in events:
        h=heads[k]
        card=deck.get(h,h)
        deck[h],hub=hub,card
        if owner.setdefault(card,eye)!=eye or source.setdefault(eye,card)!=card:
            return False
    return True


def panel_check(events,ties,classes,word):
    banks=[[],[]]
    pair=[[],[]]
    for raw,x in events:
        bank=(word>>classes[x])&1
        banks[bank].append((raw,x))
    bank_at={raw:b for b,items in enumerate(banks) for raw,x in items}
    for a,b in ties:
        if bank_at[a]!=bank_at[b]:
            return False
        pair[bank_at[a]].append((a,b))
    return all(replay_check(x,t) for x,t in zip(banks,pair,strict=True))


def evaluate(rows,gap):
    groups=tie_columns(gap)
    cards={ (n,x) for n in START for x in rows[n][START[n]:END[n]] }
    constraints=[[(n,rows[n][i]) for n,i in g] for g in groups]
    parent=parent_map(cards,constraints)
    known={parent[v] for g in constraints for v in g}
    index={v:i for i,v in enumerate(sorted(known))}
    panels={}
    for n in ("W1","E2"):
        events=list(enumerate(rows[n][START[n]:END[n]],START[n]))
        ties=[tuple(i for m,i in g if m==n) for g in groups if any(m==n for m,i in g)]
        assert all(len(p)==2 for p in ties)
        unknown=sorted({parent[n,x] for i,x in events}-known)
        indices=index|{x:i for i,x in enumerate(unknown,len(index))}
        classes={x:indices[parent[n,x]] for i,x in events}
        panels[n]=(events,ties,classes,len(unknown))
    counts=Counter()
    survivors=[]
    all_local={}
    for n,(events,ties,classes,extra) in panels.items():
        all_local[n]=dict(extra=extra,one_hub=panel_check(events,ties,classes,0))
    for seed in range(0,1<<len(index),2):
        passed={}
        for n,(events,ties,classes,extra) in panels.items():
            routes=[]
            for mask in range(1<<extra):
                word=seed | (mask<<len(index))
                counts[n]+=1
                if panel_check(events,ties,classes,word):
                    routes.append(word)
            if not routes:
                break
            passed[n]=routes
            counts[n+"_seed"]+=1
        if len(passed)==2:
            survivors.append(dict(seed=seed,words=passed))
    assert counts["E2"]+counts["W1"] <= 1<<22
    return dict(classes=len(index),counts=counts,local=all_local,survivors=survivors)


def plant():
    rng=Random(49984)
    initial=[list(range(0,6)),list(range(6,12))]
    code=[(rng.randrange(2),rng.randrange(5)) for _ in range(12)]
    bridge=[(rng.randrange(2),rng.randrange(5)) for _ in range(5)]
    deck=[a.copy() for a in initial]
    outputs=[]
    events=code+bridge+code
    for bank,head in events:
        d=deck[bank]
        d[head],d[-1]=d[-1],d[head]
        outputs.append(d[-1])
    classes={x:x//6 for x in range(12)}
    assert panel_check(list(enumerate(outputs)),[(i,i+17) for i in range(12)],classes,2)
    assert not replay_check([(0,1),(1,1)],[])


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    plant()
    result={gap:evaluate(rows,gap) for gap in (11,12)}
    paths=(source,HERE/"PLAN.md",Path(__file__))
    payload=dict(results=result,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                       for p in paths})
    (HERE/"result.json").write_text(json.dumps(payload,indent=2)+"\n")
    for gap,r in result.items():
        print(gap,r["classes"],r["counts"],len(r["survivors"]),r["local"])


if __name__=="__main__":
    main()
