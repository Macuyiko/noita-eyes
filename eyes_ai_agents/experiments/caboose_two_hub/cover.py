"""Find the minimum cover of Caboose card classes by independently valid banks."""
from collections import defaultdict
from functools import cache
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

from run import HERE, ROOT, START, END, parent_map, tie_columns


def bank(events, links):
    groups=[]
    for n,seq in events.items():
        last={}
        for k,(pos,eye) in enumerate(seq):
            if eye in last:
                j=last[eye]+1
                if j==k:
                    return None
                groups.append(((n,seq[j][0]),(n,pos)))
            last[eye]=k
    active={(n,pos) for n,seq in events.items() for pos,eye in seq}
    if not active:
        return 0
    groups.extend(tuple(x for x in group if x in active) for group in links
                  if group[0] in active)
    roots=parent_map(active,groups)
    # Shared components are allocated first, then panel-exclusive ones
    # can reuse the same physical heads across independent resets.
    occupied={n:set() for n in events}
    panels=defaultdict(set)
    for (n,pos),root in roots.items():
        panels[root].add(n)
    index={}
    for root,names in sorted(panels.items(),key=lambda x:(-len(x[1]),x[0])):
        unavailable=set().union(*(occupied[n] for n in names))
        h=next(i for i in range(len(roots)) if i not in unavailable)
        index[root]=h
        for n in names:
            occupied[n].add(h)
    for n,seq in events.items():
        slots={}
        hub=-1
        a,b={},{}
        for pos,eye in seq:
            h=index[roots[n,pos]]
            card=slots.get(h,h)
            slots[h],hub=hub,card
            if a.setdefault(card,eye)!=eye or b.setdefault(eye,card)!=card:
                return None
    return max(map(len,occupied.values()))+1


def build(rows,gap,joint):
    names=("W1","E2") if joint else ("W1",)
    events={n:list(enumerate(rows[n][START[n]:END[n]],START[n])) for n in names}
    links=[tuple(x for x in group if x[0] in names) for group in tie_columns(gap)]
    cards={(n,x) for n,seq in events.items() for _,x in seq}
    roots=parent_map(cards,[[(n,rows[n][i]) for n,i in g] for g in links])
    w1={roots["W1",x] for i,x in events["W1"]}
    index={r:i for i,r in enumerate(sorted(w1)+sorted(set(roots.values())-w1))}
    by_class={n:[(p,x,1<<index[roots[n,x]]) for p,x in seq] for n,seq in events.items()}
    return by_class,links,len(w1),len(index)


def evaluate(rows,gap,joint):
    events,links,w1,total=build(rows,gap,joint)
    assert total<=23 and w1<=19
    valid={}
    w1_valid=0
    full=(1<<total)-1
    # First check the W1 projection. A bank absent from W1 may
    # still contain E2 cards, so the zero W1 mask is included.
    wlinks=[tuple(x for x in g if x[0]=="W1") for g in links]
    for wmask in range(1<<w1):
        wseq=[(p,x) for p,x,c in events["W1"] if c&wmask]
        score=bank({"W1":wseq},wlinks)
        if score is None:
            continue
        w1_valid+=1
        if not joint:
            if wmask:
                valid[wmask]=score
            continue
        for ext in range(1<<(total-w1)):
            mask=wmask | (ext<<w1)
            if mask:
                eseq=[(p,x) for p,x,c in events["E2"] if c&mask]
                score=bank({"W1":wseq,"E2":eseq},links)
                if score is not None:
                    valid[mask]=score
    options=[[] for _ in range(total)]
    for mask in valid:
        for i in range(total):
            if mask>>i&1:
                options[i].append(mask)

    @cache
    def cover(left,banks,slots):
        if not left:
            return ()
        if not banks or not slots:
            return None
        i=min((i for i in range(total) if left>>i&1),key=lambda i:len(options[i]))
        for mask in options[i]:
            cost=valid[mask]
            if cost<=slots and mask&left==mask:
                rest=cover(left^mask,banks-1,slots-cost)
                if rest is not None:
                    return (mask,*rest)
        return None

    winner=None
    for budget in range(1,total+1):
        winner=cover(full,budget,83)
        if winner is not None:
            break
    return dict(w1_classes=w1,classes=total,w1_valid=w1_valid,valid_count=len(valid),
                minimum=None if winner is None else len(winner),
                witness=None if winner is None else
                [dict(mask=m,slots=valid[m],eyes={n:sorted({x for p,x,c in seq if c&m})
                                                 for n,seq in events.items()}) for m in winner],
                visited=cover.cache_info().misses)


def main():
    source=ROOT/"data/corpus.json"
    rows=json.loads(source.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    cases={}
    for gap in (11,12):
        for joint in (True,False):
            key=f"{gap}_{'joint' if joint else 'W1'}"
            cases[key]=evaluate(rows,gap,joint)
            print(key,{k:v for k,v in cases[key].items() if k!="witness"},flush=True)
    paths=(source,HERE/"COVER_PLAN.md",HERE/"run.py",Path(__file__))
    payload=dict(cases=cases,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                   for p in paths})
    (HERE/"cover_result.json").write_text(json.dumps(payload,indent=2)+"\n")


if __name__=="__main__":
    main()
