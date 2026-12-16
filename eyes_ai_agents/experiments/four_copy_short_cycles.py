"""Guarded arbitrary ordinary shuffle: necessary orbit sizes and constructive local replay."""
import hashlib
import json
import math
import random
from collections import defaultdict
from pathlib import Path
from four_copy_letter_shapes import constraints
from four_copy_ordinary_orbits import ROOT,layout


def domains(rows,k):
    eq,ne=constraints(rows,k)
    heads=sorted({h for cells in layout(k).values() for h in cells.values()})
    # Deck after an ordinary letter is deck[A(j)]; guard A(h_next)!=h_ordinary.
    ne += [(g,h,-1) for g in heads if g not in range(100,104) for h in heads]
    graph=defaultdict(list)
    for x,y,d in eq:
        graph[x].append((y,d))
        graph[y].append((x,-d))
    parts=[]
    seen=set()
    for x in heads:
        if x in seen:continue
        pos={x:0}
        queue=[x]
        period=0
        while queue:
            u=queue.pop()
            for v,d in graph[u]:
                off=pos[u]+d
                if v in pos:period=math.gcd(period,off-pos[v])
                else:pos[v]=off;queue.append(v)
        seen.update(pos)
        forbid={pos[x]+d-pos[y] for x,y,d in ne if x in pos and y in pos}
        lengths=[n for n in range(1,84) if period%n==0 and all(f%n for f in forbid)]
        parts.append((pos,lengths))
    return parts


def construct(rows,k,parts):
    pos={}
    perm=[]
    for group,lengths in parts:
        n=lengths[0]
        base=len(perm)
        perm.extend(base+(x+1)%n for x in range(n))
        pos.update({h:base+d%n for h,d in group.items()})
    if len(perm)>83:return dict(separate_size=len(perm))
    used=len(perm)
    perm+=list(range(used,83))
    heads=set(pos.values())
    roots={}
    specials={}
    for name,cells in layout(k).items():
        prev=None
        seg=[]
        for t,h in sorted(cells.items()):
            seg.append((t,h))
            if h not in range(100,104) and t!=max(cells):continue
            occupied={}
            for i,(u,g) in enumerate(seg):
                s=pos[g]
                for _ in range(i):s=perm[s]
                assert occupied.setdefault(s,rows[name][u])==rows[name][u]
            if prev:
                old,m=prev
                c=old[m]
                if c in occupied.values():
                    s=next(s for s in occupied if occupied[s]==c)
                    if s in heads:return dict(separate_size=used,collision=(name,t,m,c))
                else:
                    s=next(s for s in range(83) if s not in occupied and s not in heads)
                    occupied[s]=c
            spare=iter(sorted(set(range(83))-set(occupied.values())))
            deck=[occupied[j] if j in occupied else next(spare) for j in range(83)]
            assert len(set(deck))==83
            if prev:specials[m]=[old.index(c) for c in deck]
            else:roots[name]=deck
            for u,g in seg:
                assert deck[pos[g]]==rows[name][u]
                if g in range(100,104):prev=deck,pos[g]
                else:deck=[deck[j] for j in perm]
            seg=[]
    tails={}
    for name,cells in layout(k).items():
        deck=roots[name]
        for t,h in sorted(cells.items()):
            assert deck[pos[h]]==rows[name][t]
            deck=[deck[j] for j in specials.get(pos[h],perm)]
        start=max(cells)+1
        passed=0
        for c in rows[name][start:]:
            g=deck.index(c)
            if g not in heads:break
            deck=[deck[j] for j in specials.get(g,perm)]
            passed+=1
        tails[name]=dict(start=start,passed=passed,available=len(rows[name])-start)
    assert all(specials.get(h,perm)[g]!=h for h in heads for g in heads)
    key=dict(ordinary=perm,roots=roots,moves=specials,heads=pos)
    return dict(separate_size=used,forward_extension=tails,key=key,key_sha256=hashlib.sha256(json.dumps(key,sort_keys=True).encode()).hexdigest())


def plant(seed,k):
    rng=random.Random(seed)
    perm=[]
    starts=[]
    while len(perm)<=76:
        n=rng.choice([3,5,7])
        b=len(perm)
        starts.append(b)
        perm.extend(b+(x+1)%n for x in range(n))
    perm+=list(range(len(perm),83))
    cells=layout(k)
    hs={h:rng.choice(starts[4:]) for counts in cells.values() for h in counts.values()}
    moves={}
    for m in range(4):
        h=100+m
        hs[h]=starts[m]
        row=rng.sample(range(83),83)
        a=row.index(hs[h])
        row[a],row[1]=row[1],row[a]
        moves[h]=row
    rows={}
    roots={}
    for name,panel in cells.items():
        deck=rng.sample(range(83),83)
        roots[name]=deck
        rows[name]=[None]*(max(panel)+1)
        for t,h in sorted(panel.items()):
            rows[name][t]=deck[hs[h]]
            deck=[deck[j] for j in moves.get(h,perm)]
    for g,lengths in domains(rows,k):
        h=hs[next(iter(g))]
        u=perm[h]
        n=1
        while u!=h:u=perm[u];n+=1
        assert n in lengths
    return hashlib.sha256(json.dumps([hs,perm,moves,roots],sort_keys=True).encode()).hexdigest()


def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_text())['full']
    out={}
    for k in (4,5,6):
        parts=domains(rows,k)
        out[k]=dict(parts=parts,fit=construct(rows,k,parts))
        print(k,[(list(g),ds[0]) for g,ds in parts if ds[0]>2],[(key,v) for key,v in out[k]['fit'].items() if key!='key'])
    path=Path(__file__)
    path.with_suffix('.json').write_text(json.dumps(dict(cases=out,plants=[plant(191400+i,(4,5,6)[i%3]) for i in range(36)],frame='Raw0 W1 50/80 E2 55/90, offsets [-18,16), E2 raw71 ordinary, arbitrary panel entries. Exposed.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,path,path.with_name('four_copy_letter_shapes.py'),path.with_name('four_copy_ordinary_orbits.py'))})))
if __name__=='__main__':main()
