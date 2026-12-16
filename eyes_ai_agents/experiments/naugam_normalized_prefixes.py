"""Normalize the initial header swap before comparing or constructing body prefixes."""
import hashlib
import itertools
import json
import random
from collections import Counter,defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
N=83


def bounds(rows,length):
    words=[tuple(r[1:1+length]) for r in rows.values()]
    headers={r[0] for r in rows.values()}
    assert headers.isdisjoint(set().union(*words))
    shapes=list(dict.fromkeys(words))
    states={(0,(0,)*len(shapes))}
    for word in words:
        new=set()
        for mask,untouched in states:
            counts=list(untouched);counts[shapes.index(word)]+=1
            new.add((mask,tuple(counts)))
            for card in set(word)-{66}:
                if not (mask>>card)&1:new.add((mask|1<<card,untouched))
        states=new
    return dict(max_words=max(9-sum(ct)+sum(c>0 for c in ct) for m,ct in states),
                min_equal_pairs=min(sum(c*(c-1)//2 for c in ct) for _,ct in states))


def fit(rows,targets,length,D,S,K,rng,budget):
    headers={n:r[0] for n,r in rows.items()}
    active={headers[n]:v for n,v in targets.items()}
    mates={v:h for h,v in active.items()}
    assert len(mates)==len(active)
    labels={v for r in rows.values() for v in r[1:1+length]}
    normalized={n:[(headers[n] if c==targets.get(n) else c) for c in row[1:1+length]] for n,row in rows.items()}
    base=list(range(N))
    def rotate(d):return d[-S:]+d[:-S] if S else d[:]
    def advance(d,h):
        d=d.copy();j=(h+D)%N
        d[h],d[j]=d[j],d[h]
        return rotate(d)
    nodes=0
    def visit(slots):
        nonlocal nodes
        nodes+=1
        if nodes>budget:return None
        forbidden=set(slots.values())
        domains={}
        cache={():rotate(base)}
        for w in normalized.values():
            prefix=()
            for c in w:
                deck=cache[prefix];prefix+= (c,)
                if prefix in cache:continue
                if c not in slots:
                    canonical=active.get(c,c)
                    domain=domains.setdefault(canonical,set(base))
                    readable=set(deck[:K])-forbidden
                    if c in active:readable={(h+D)%N for h in readable if h<K}
                    domain.intersection_update(readable)
                    break
                h=deck.index(slots[c])
                if h>=K:return None
                cache[prefix]=advance(deck,h)
        if not domains:
            choices=[h for h in range(K) if h not in forbidden and (h+D)%N not in {slots[c] for c in labels}]
            rest=[h for h in headers.values() if h not in active]
            if len(choices)<len(rest):return None
            return slots|dict(zip(rest,choices))
        for c,dom in domains.items():
            dom.difference_update(forbidden)
            if c in mates:dom.intersection_update({(h+D)%N for h in range(K) if h not in forbidden})
        c=min(domains,key=lambda c:(len(domains[c]),c))
        candidates=sorted(domains[c]);rng.shuffle(candidates)
        for slot in candidates:
            extended=slots|{c:slot}
            if c in mates:extended[mates[c]]=(slot-D)%N
            result=visit(extended)
            if result is not None:return result
            if nodes>=budget:break
        return None
    slots=visit({})
    if slots is None:return None
    used={v:c for c,v in slots.items()};spare=iter(sorted(set(base)-set(slots)))
    root=[used[i] if i in used else next(spare) for i in base]
    decoded={}
    for n,r in rows.items():
        deck=root.copy();word=[]
        for c in r[:1+length]:
            h=deck.index(c);assert h<K
            word.append(h);deck=advance(deck,h)
        decoded[n]=word
    groups=len({tuple(w[1:]) for w in decoded.values()})
    return dict(D=D,S=S,K=K,root=root,heads=decoded,groups=groups,targets=targets,nodes=nodes)


if __name__=='__main__':
    source=ROOT/'data/corpus.json';rows=json.loads(source.read_bytes())['full']
    table=[bounds(rows,d) for d in range(1,7)]
    rng=random.Random(37)
    out={}
    for length in (6,5):
        best=None
        for trial in range(1200):
            K=41
            D=rng.choice(list(range(1,22))+list(range(62,83)))
            S=(rng.choice([41,42])-D)%83
            if length==6:
                late=rng.sample(['E3','W4','E4','E5'],3)
                cards=rng.sample([5,49,75,54,2],3)
            else:
                late=rng.sample(['W2','W3','E3','W4','E4','E5'],4)
                cards=[5,49,75,54];rng.shuffle(cards)
            targets=dict(zip(late,cards))
            candidates=[c for c in (5,48,62,13) if c not in cards]
            targets.update(zip(['E1','W1'],rng.sample(candidates,2)))
            answer=fit(rows,targets,length,D,S,K,rng,250)
            if answer:
                best=answer;break
        print(length,trial+1,best and (best['D'],best['S'],best['groups']),flush=True)
        out[length]=dict(trials=trial+1,witness=best)
    # Joint sharpness over every reported depth, with unchanged offsets.
    rng=random.Random(67)
    D=rng.choice([1,2,3,4,79,80,81,82]);S=(41-D)%83
    cards=[5,49,75,54];rng.shuffle(cards)
    corrections=dict(zip(['E3','W4','E4','E5'],cards))|{'E1':48,'W1':62}
    joint={}
    for name,targets in [('separated',corrections),('literal',{})]:
        w=fit(rows,targets,6,D,S,41,rng,500)
        assert w and 41<=(D+S)%83<=42
        by_depth=[]
        for d in range(1,7):
            groups=Counter(tuple(seq[1:d+1]) for seq in w['heads'].values())
            summary=dict(max_words=len(groups),min_equal_pairs=sum(v*(v-1)//2 for v in groups.values()))
            if name=='separated':assert summary==table[d-1]
            else:assert len(groups)==len({tuple(row[1:1+d]) for row in rows.values()})
            by_depth.append(summary)
        continuation={}
        for n,r in rows.items():
            deck=w['root'].copy()
            for i,h in enumerate(w['heads'][n]):
                assert deck[h]==r[i]
                j=(h+D)%N;deck[h],deck[j]=deck[j],deck[h]
                deck=deck[N-S:]+deck[:N-S]
            count=0
            for c in r[7:]:
                h=deck.index(c)
                if h>=41:break
                j=(h+D)%N;deck[h],deck[j]=deck[j],deck[h]
                deck=deck[N-S:]+deck[:N-S];count+=1
            continuation[n]=count
        joint[name]=dict(witness=w,by_depth=by_depth,continuation=continuation,key_sha256=hashlib.sha256(json.dumps([D,S,41,w['root']]).encode()).hexdigest())
    # Check conjugation directly for arbitrary offsets, random words and roots.
    checks=random.Random(99)
    for _ in range(200):
        D=checks.randrange(1,N);S=checks.randrange(N)
        root=checks.sample(range(N),N);h=checks.randrange(N)
        a,b=root[h],root[(h+D)%N]
        real=root.copy();real[h],real[(h+D)%N]=real[(h+D)%N],real[h]
        real=real[-S:]+real[:-S];plain=root[-S:]+root[:-S]
        for j in checks.choices(range(N),k=30):
            c=real[j]
            assert plain[j]==(a if c==b else b if c==a else c)
            for deck in (real,plain):
                v=(j+D)%N;deck[j],deck[v]=deck[v],deck[j];deck[:]=deck[-S:]+deck[:-S]
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(bounds=table,results=out,joint=joint,random_conjugation_checks=200,frame='raw0 distinct headers; body prefixes start raw1; exposed openings',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,path)})))
