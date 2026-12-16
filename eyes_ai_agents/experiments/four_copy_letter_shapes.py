"""Character-independent head equality restrictions for the N1896 ordinary clock."""
from collections import defaultdict
from itertools import combinations
import hashlib
import json
import math
from pathlib import Path
import random

from four_copy_ordinary_orbits import ROOT, layout

PRE=list(range(-18,0))
PIVOTS=(4,5,6)


def constraints(rows,k):
    eq=[]
    ne=[]
    for panel,cells in layout(k).items():
        segment=[]
        for t,h in sorted(cells.items()):
            eye=rows[panel][t]
            for u,g,other in segment:
                (eq if eye==other else ne).append((g,h,u-t))
            segment.append((t,h,eye))
            if 100<=h<104:
                segment=[]
    all_heads=set().union(*(set(d.values()) for d in layout(k).values()))
    ne.extend((g,h,0) for g in range(100,104) for h in all_heads if h!=g)
    return list(set(eq)),list(set(ne))


def possible(base,ties,distinct=()):
    eq,ne=base
    graph=defaultdict(list)
    for x,y,d in eq+[(a,b,0) for a,b in ties]:
        graph[x].append((y,d))
        graph[y].append((x,-d))
    components={}
    offsets={}
    periods=[]
    for x in graph:
        if x in offsets:continue
        part=len(periods)
        offsets[x]=0
        components[x]=part
        period=0
        queue=[x]
        while queue:
            u=queue.pop()
            for v,d in graph[u]:
                off=offsets[u]+d
                if v in offsets:period=math.gcd(period,off-offsets[v])
                else:
                    offsets[v]=off
                    components[v]=part
                    queue.append(v)
        periods.append(period)
    bad=[set() for _ in periods]
    for x,y,d in ne+[(a,b,0) for a,b in distinct]:
        if x in components and components[x]==components.get(y):
            diff=offsets[x]+d-offsets[y]
            if not diff:return False
            bad[components[x]].add(abs(diff))
    return all(any(period%n==0 and all(d%n for d in ds) for n in range(1,84)) for period,ds in zip(periods,bad))


def clique(edges):
    es=set(edges)
    best=[]
    def visit(taken,remaining):
        nonlocal best
        if len(taken)>len(best):best=taken
        while len(taken)+len(remaining)>len(best):
            h,*remaining=remaining
            visit(taken+[h],[a for a in remaining if (h,a) in es])
    visit([],PRE)
    return best


def main():
    source=ROOT/'data/corpus.json'
    rows=json.loads(source.read_text())['full']
    bases=[constraints(rows,k) for k in PIVOTS]
    pairs=list(combinations(PRE,2))
    blocked=[{p for p in pairs if not possible(b,[p])} for b in bases]
    hard=set.intersection(*blocked)
    # All three-equal patterns with individually admissible pair equalities.
    triples=[]
    for group in combinations(PRE,3):
        edges=list(combinations(group,2))
        if hard.intersection(edges):
            continue
        if not any(possible(base,edges) for base in bases):
            triples.append(group)
    fits=Path(__file__).with_name('four_copy_ordinary_orbits.json')
    plants=[]
    for k,b in zip(PIVOTS,bases):
        record=json.loads(fits.read_text())['fits'][str(k)]
        heads=record['key']['heads']
        ties=[(a,c) for a,c in pairs if heads[str(a)]==heads[str(c)]]
        assert possible(b,ties,[p for p in pairs if p not in ties])
        plants.append([record['key_sha256'],len(ties)])
    # Fresh physical controls, explicitly planting letters that repeat in training.
    rng=random.Random(1912)
    for rep in range(48):
        k=PIVOTS[rep%3]
        hs={h:rng.randrange(12) if h<100 or h==200 else 12+h-100 for h in set().union(*(set(d.values()) for d in layout(k).values()))}
        per=[rng.sample(range(83),83) for _ in range(5)]
        roots={}
        r={}
        for name,cells in layout(k).items():
            deck=rng.sample(range(83),83)
            roots[name]=deck
            r[name]=[None]*(max(cells)+1)
            for t,h in sorted(cells.items()):
                r[name][t]=deck[hs[h]]
                deck=[deck[j] for j in per[1+h-100 if 100<=h<104 else 0]]
        ties=[p for p in pairs if hs[p[0]]==hs[p[1]]]
        assert possible(constraints(r,k),ties,[p for p in pairs if p not in ties])
        plants.append([hashlib.sha256(json.dumps([hs,per,roots],sort_keys=True).encode()).hexdigest(),len(ties)])
    books=[ROOT/'experiments/english_grimm_source/en_letters.txt',ROOT/'experiments/lumikki_rank_source/fi_space.normalized.txt']
    results={}
    for book in books:
        txt=book.read_text(encoding="utf-8").strip().replace(" ","")
        assert all(c.isalpha() for c in txt)
        counts=[[0,0],[0,0]]
        for _ in range(512):
            at=rng.randrange(len(txt)//2,len(txt)-17)
            w=txt[at:at+18]
            for n,seq in enumerate([w,rng.sample(list(w),18)]):
                ties=[(a,b) for a,b in pairs if seq[a+18]==seq[b+18]]
                ok=[i for i in range(3) if not blocked[i].intersection(ties)]
                counts[n][0]+=bool(ok)
                counts[n][1]+=any(possible(bases[i],ties,[p for p in pairs if p not in ties]) for i in ok)
        results[book.name]=counts
    out=dict(positions=PRE,pivots=PIVOTS,impossible=[sorted(s) for s in blocked],common=sorted(hard),extra_impossible_triples=triples,cliques=[clique(s) for s in blocked],common_clique=clique(hard),benchmark=results,plants=plants,seed=1912,frame="Retrospective W1 raw 50/80 E2 55/90 offset [-18,16); shared PT except named pivot, ordinary E2 gap; distinct heads for distinct letters. Bounds are necessary only.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [source,*books,Path(__file__),Path(__file__).with_name("four_copy_ordinary_orbits.py"),fits]})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print('triples',len(triples),triples[:6]);print([len(s) for s in blocked],len(hard),out['cliques'],out['common_clique'],results)
if __name__=="__main__":main()


