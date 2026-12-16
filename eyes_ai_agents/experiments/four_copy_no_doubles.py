"""Pack the head positions of a fixed label-swap trail on the 83-cycle."""
import hashlib
import itertools
import json
import random
from collections import defaultdict
from pathlib import Path
from four_copy_two_edits import ROOT, layout
N=83
FULL=(1<<N)-1
PAIR=(3,8)


def trail(rows,key):
    heads={int(h):v for h,v in key['heads'].items()}
    moves={int(h):v for h,v in key['moves'].items()}
    swaps={}
    for n,cells in layout(PAIR).items():
        deck=key['roots'][n].copy()
        for t,h in cells.items():
            pos=heads[h]
            assert deck[pos]==rows[n][t]
            if pos in moves:
                a,b=moves[pos]
                assert pos not in (a,b)
                swaps[h]=[deck[a],deck[b]]
                deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
    return swaps


def pack(rows,swaps,separate,limit=2_000_000):
    panels=layout(PAIR)
    graph=defaultdict(list)
    reads=[]
    for n,cells in panels.items():
        labels=list(range(N))
        prev={}
        for t,h in cells.items():
            c=rows[n][t];base=labels[c]
            reads.append((n,t,h,base))
            if base in prev:
                u,g=prev[base]
                graph[g].append((h,u-t))
                graph[h].append((g,t-u))
            prev[base]=t,h
            if h in swaps:
                a,b=swaps[h]
                assert c not in (a,b)
                labels[a],labels[b]=labels[b],labels[a]
    types=sorted({h for n,t,h,c in reads})
    comp={};off={}
    for h in types:
        if h in comp:continue
        comp[h]=h;off[h]=0;q=[h]
        while q:
            g=q.pop()
            for u,delta in graph[g]:
                if u not in comp:
                    comp[u]=h;off[u]=(off[g]+delta)%N;q.append(u)
                assert off[u]==(off[g]+delta)%N
    forbidden=defaultdict(set)
    def forbid(g,i,h,j):
        # gauge[h]-gauge[g] must differ from off[g]+i-off[h]-j
        a,b=comp[g],comp[h]
        d=(off[g]+i-off[h]-j)%N
        forbidden[a,b].add(d);forbidden[b,a].add((-d)%N)
    for (n,t,h,c),(m,u,g,d) in itertools.combinations(reads,2):
        if n==m and c!=d:forbid(h,t,g,u)
    for h,g in itertools.combinations(types,2):
        forbid(h,1,g,0);forbid(g,1,h,0)
        if separate and (h in swaps or g in swaps):forbid(h,0,g,0)
    variables=sorted(set(comp.values()))
    if any(0 in forbidden[a,a] for a in variables):return dict(status='impossible',nodes=0)
    def rotate(mask,d):
        return ((mask<<d)|(mask>>(N-d)))&FULL
    allowed={(a,b):[rotate(FULL^sum(1<<d for d in forbidden[a,b]),v) for v in range(N)] for a in variables for b in variables if a!=b}
    nodes=0
    def search(domains,fixed):
        nonlocal nodes
        nodes+=1
        if nodes>=limit:raise TimeoutError
        if not domains:return fixed
        a=min(domains,key=lambda x:(domains[x].bit_count(),-sum(len(forbidden[x,y]) for y in domains if x!=y)))
        mask=domains[a]
        while mask:
            bit=mask&-mask;mask-=bit
            v=bit.bit_length()-1
            rest={b:d&allowed[a,b][v] for b,d in domains.items() if b!=a}
            if all(rest.values()):
                witness=search(rest,fixed|{a:v})
                if witness is not None:return witness
    first=max(variables,key=lambda a:sum(len(forbidden[a,b]) for b in variables if b!=a))
    try:solution=search({b:(1 if b==first else FULL) for b in variables},{})
    except TimeoutError:return dict(status='cap',nodes=nodes)
    if solution is None:return dict(status='impossible',nodes=nodes)
    hs={h:(solution[comp[h]]+off[h])%N for h in types}
    result=dict(status='placed',nodes=nodes,heads=hs)
    if not separate:return result
    roots={};moves={}
    for n,cells in panels.items():
        slots={(hs[h]+t-min(cells))%N:c for m,t,h,c in reads if m==n}
        spare=iter(sorted(set(range(N))-set(slots.values())))
        deck=[slots[i] if i in slots else next(spare) for i in range(N)]
        roots[n]=deck.copy()
        for t,h in cells.items():
            assert deck[hs[h]]==rows[n][t]
            if h in swaps:
                a,b=[deck.index(c) for c in swaps[h]]
                moves[hs[h]]=[a,b];deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
    key=dict(roots=roots,moves=moves,heads=hs)
    assert trail(rows,key)==swaps
    assert all((h-1)%N not in hs.values() for h in hs.values())
    result.update(status='replayed',key=key,key_sha256=digest(key))
    return result


def digest(obj):return hashlib.sha256(json.dumps(obj,sort_keys=True).encode()).hexdigest()


def plant(seed):
    rng=random.Random(seed)
    panels=layout(PAIR)
    types=sorted(set().union(*(set(d.values()) for d in panels.values())))
    heads=dict(zip(types,rng.sample(list(range(0,82,2)),len(types))))
    roots={};moves={};rows={}
    for n,cells in panels.items():
        deck=rng.sample(range(N),N);roots[n]=deck.copy();rows[n]=[None]*(max(cells)+1)
        for t,h in cells.items():
            v=heads[h];rows[n][t]=deck[v]
            if 100<=h<108:
                a,b=rng.sample([j for j in range(N) if j!=v],2)
                moves[v]=[a,b];deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
    return rows,dict(roots=roots,moves=moves,heads=heads)


def diagnostics(rows,key):
    heads=key['heads'];alphabet=set(heads.values());moves=key['moves']
    def landing(x,h):
        a,b=moves.get(h,(-1,-1))
        return ((b if x==a else a if x==b else x)-1)%N
    counts=[0]*N
    for h in alphabet:counts[landing(h,h)]+=1
    lags=[]
    for d in range(1,9):
        prob=sum(counts[h] for h in alphabet)/len(alphabet)**(d+1)
        observed=sum(sum(x==y for x,y in zip(row,row[d:])) for row in rows.values())
        lags.append(dict(lag=d,observed=observed,iid_uniform_expected=prob*sum(len(row)-d for row in rows.values())))
        following=[0]*N
        for x,v in enumerate(counts):
            for h in alphabet:following[landing(x,h)]+=v
        counts=following
    continuation={}
    for n,cells in layout(PAIR).items():
        deck=key['roots'][n].copy()
        extra=[]
        for t in range(min(cells),len(rows[n])):
            v=deck.index(rows[n][t])
            if t in cells:assert v==heads[cells[t]]
            elif v in alphabet:extra.append(v)
            else:break
            if v in moves:
                a,b=moves[v];deck[a],deck[b]=deck[b],deck[a]
            deck=deck[1:]+deck[:1]
        continuation[n]=extra
    return dict(alphabet_size=len(alphabet),distinct_swaps=len({tuple(sorted(v)) for v in moves.values()}),lags=lags,continuation=continuation)


if __name__=='__main__':
    source=ROOT/'data/corpus.json'
    prior=Path(__file__).with_name('four_copy_label_clauses.json')
    rows=json.loads(source.read_bytes())['full']
    key=json.loads(prior.read_bytes())['results']['(3, 8)']['key']
    swaps=trail(rows,key)
    controls=[]
    for seed in range(8):
        r,k=plant(seed)
        fit=pack(r,trail(r,k),True)
        assert fit['status']=='replayed'
        controls.append(dict(seed=seed,input_sha256=digest(r),plant_key_sha256=digest(k),replay_sha256=fit['key_sha256'],nodes=fit['nodes']))
    results=[pack(rows,swaps,True)]
    if results[0]['status']!='replayed':results.append(pack(rows,swaps,False))
    if results[0]['status']=='replayed':results[0]['diagnostics']=diagnostics(rows,results[0]['key'])
    print([(r['status'],r['nodes']) for r in results],flush=True)
    out=dict(controls=controls,results=results,swaps=swaps,original_double_pairs=[(h,(h-1)%N) for h in sorted(set(key['heads'].values())) if (h-1)%N in key['heads'].values()],coordinates='raw W1 50/80 E2 55/90, offsets [-18,16), ordinary gap',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (prior,source,Path(__file__),Path(__file__).with_name('four_copy_two_edits.py'))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
