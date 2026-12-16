"""Root and shared-ciphertext-prefix card propagation for regularly cut decks."""
import hashlib
import json
import random
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from naugam_full_domains import ALL,N,ROOT,rot,step

K,D,S=37,40,2


def initial_positions(stride,headers):
    result=[]
    for pos in range(N):
        slots=[(pos+p*stride+headers*S)%N for p in range(9)]
        misses=[v for v in slots if v>=K]
        if not misses or (headers and len(misses)==1 and (misses[0]-D)%N<K):
            result.append(pos)
    return result


def prepare(rows,stride):
    layers=[[[ALL]*N for _ in range(len(r)+1)] for r in rows]
    trie={}
    for p,row in enumerate(rows):
        for t,c in enumerate(row):
            layers[p][t][c]=(1<<K)-1
        for t in range(len(row)+1):
            trie.setdefault(tuple(row[:t]),[]).append(p)
    groups=[(len(word),ids) for word,ids in trie.items() if len(ids)>1]
    return layers,groups


def prune(rows,layers,groups,stride,limit=18):
    for _ in range(limit):
        old=sum(m.bit_count() for panel in layers for layer in panel for m in layer)
        for t,ids in groups:
            for c in range(N):
                m=ALL
                for p in ids:m &= rot(layers[p][t][c],-p*stride)
                if not m:return False
                for p in ids:layers[p][t][c]=rot(m,p*stride)
        for p,row in enumerate(rows):
            states=layers[p]
            for indices in (range(len(row)),reversed(range(len(row)))):
                for i in indices:
                    if not step(states[i],states[i+1],row[i],D,S):return False
            for state in states:
                used=0
                for m in state:
                    if not m or (not m&(m-1) and used&m):return False
                    if not m&(m-1):used|=m
                if used:
                    for c,m in enumerate(state):
                        if m&(m-1):state[c]&=~used
        if sum(m.bit_count() for panel in layers for layer in panel for m in layer)==old:break
    return True


def test(args):
    rows,stride,headers=args
    layers,groups=prepare(rows,stride)
    mask=sum(1<<v for v in initial_positions(stride,headers))
    layers[0][0][66]&=mask
    if not prune(rows,layers,groups,stride):return dict(stride=stride,status='excluded')
    return root_branches(rows,layers,groups,stride)


def root_branches(rows,layers,groups,stride):
    n,c,m=min((v.bit_count(),c,v) for c,v in enumerate(layers[0][0]) if v.bit_count()>1)
    tried=0
    for pos in range(N):
        if not m>>pos&1:continue
        child=[[layer.copy() for layer in panel] for panel in layers]
        child[0][0][c]=1<<pos
        tried+=1
        if prune(rows,child,groups,stride):
            return dict(stride=stride,status='open',card=c,first_surviving_slot=pos,tried=tried,domain=n)
    return dict(stride=stride,status='excluded',card=c,tried=tried,domain=n)


def run():
    src=ROOT/'data/corpus.json'
    raw=json.loads(src.read_bytes())['full']
    assert sum(map(len,raw.values()))==1036
    # A shared ciphertext prefix is always decodable under translated heads
    # as long as the cuts fit inside the window.
    rng=random.Random(1424)
    plants=[]
    for stride in (-3,2):
        initial=rng.sample(range(N),N);rows=[];tracks=[]
        common=[rng.randrange(24,36) if stride<0 else rng.randrange(18) for _ in range(18)]
        for p in range(9):
            cut=p*stride%N
            deck=initial[-cut:]+initial[:-cut] if cut else initial.copy()
            row=[];heads=[(h+cut)%N for h in common]+rng.choices(range(K),k=32)
            for h in heads:
                row.append(deck[h]);j=(h+D)%N
                deck[h],deck[j]=deck[j],deck[h];deck=deck[-S:]+deck[:-S]
            rows.append(row);tracks.append(heads)
        layers,groups=prepare(rows,stride)
        assert prune(rows,layers,groups,stride)
        assert all(layers[p][t][c]>>tracks[p][t]&1 for p,row in enumerate(rows) for t,c in enumerate(row))
        plants.append(stride)
    cases=[];sides=[]
    with ProcessPoolExecutor(max_workers=8) as pool:
        for start in (0,1):
            rows=[r[start:] for r in raw.values()]
            rates=[i for i in range(N) if initial_positions(i,start==0)]
            cases.append(list(pool.map(test,[(rows,i,start==0) for i in rates])))
            for side in ('E','W'):
                subset=[r[start:] for p,r in raw.items() if p.startswith(side)]
                v,g=prepare(subset,0)
                ans=root_branches(subset,v,g,0) if prune(subset,v,g,0) else dict(status='excluded')
                sides.append(dict(side=side,start=start,**ans))
    return dict(cases=cases,sides=sides,order=list(raw),plants=plants,coords='raw0 and raw1 reset; K37 D40 S2; retrospective',
                hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                        (src,Path(__file__),Path(__file__).with_name('naugam_full_domains.py'))})


if __name__=='__main__':
    r=run()
    print([[j['stride'] for j in v if j['status']=='open'] for v in r['cases']])
    Path(__file__).with_suffix('.json').write_text(json.dumps(r,indent=2))
