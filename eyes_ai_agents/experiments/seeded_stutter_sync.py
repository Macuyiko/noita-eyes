"""Build an arbitrary common chart for a synchronized class word at a literal stutter."""
from pathlib import Path
import hashlib
import json
import random
from seeded_cover_decode import assignments, table, ROOT


def matching(dom):
    owner={}
    def visit(c,seen):
        for x in sorted(dom[c]):
            if x in seen:
                continue
            seen.add(x)
            if x not in owner or visit(owner[x],seen):
                owner[x]=c
                return True
        return False
    if all(visit(c,set()) for c in sorted(dom,key=lambda v:len(dom[v]))):
        unused=iter(sorted(set(range(83))-set(dom)))
        return [owner[x] if x in owner else next(unused) for x in range(83)]


def fit(pair,rows,cls,seed,budget):
    rng=random.Random(seed)
    heads=[[h for h,v in enumerate(cls) if v==j] for j in range(3)]
    inv=[[p.index(i) for i in range(83)] for p in rows]
    nodes=0
    def walk(t,chart,dom,word):
        nonlocal nodes
        if nodes>=budget:
            return None
        nodes+=1
        if t==len(pair):
            deck=matching(dom)
            return (deck,word) if deck is not None else None
        candidates=list(range(3))
        rng.shuffle(candidates)
        for j in candidates:
            mask={chart[x] for x in heads[j]}
            update=dom.copy()
            for c in pair[t]:
                update[c]=dom.get(c,mask)&mask
            if any(not update[c] for c in pair[t]):
                continue
            found=walk(t+1,[chart[x] for x in inv[j]],update,word+[j])
            if found:
                return found
        return None
    return walk(0,list(range(83)),{},[]),nodes


if __name__=='__main__':
    corpus=ROOT/'data/corpus.json'
    frozen=Path(__file__).with_name('seeded_cover_cuts.json')
    data=json.loads(corpus.read_text())['full']
    witness=None
    attempts=[]
    for s,r in json.loads(frozen.read_text())['results'].items():
        rows=table(int(s),83,3)
        cls=next(assignments(rows,set(r['covers'][0])))
        for start in (1,25):
            pair=list(zip(data['E1'][start:50],data['W1'][start:50]))
            result,nodes=fit(pair,rows,cls,int(s),5000)
            attempts.append([s,start,nodes,bool(result)])
            if result:
                deck,word=result
                heads=[]
                for side in (0,1):
                    state=deck.copy()
                    hs=[]
                    for (a,b),j in zip(pair,word):
                        h=state.index((a,b)[side])
                        assert cls[h]==j
                        hs.append(h)
                        nxt=state.copy()
                        for x,y in enumerate(rows[j]):
                            nxt[y]=state[x]
                        state=nxt
                    heads.append(hs)
                edits=[t for t,(a,b) in enumerate(zip(*heads),start) if a!=b]
                assert edits==[25,26,27,28,33,34,35,36]
                if witness is None or start<witness['start']:
                    witness=dict(seed=s,start=start,deck=deck,classes=cls,word=word,heads=heads)
                break
        if witness and witness['start']==1:
            break
    print(attempts,'best start',witness and witness['start'])
    if witness and witness['start']==1:
        boundary={}
        fitted_rows=table(int(witness['seed']),83,3)
        for name,row in data.items():
            state=witness['deck'].copy()
            for t in range(1,len(row)):
                j=witness['classes'][state.index(row[t])]
                if j<0:
                    boundary[name]=t
                    break
                nxt=state.copy()
                for x,y in enumerate(fitted_rows[j]):
                    nxt[y]=state[x]
                state=nxt
        witness['first_illegal_raw']=boundary
        print(boundary)
    files=[corpus,frozen,Path(__file__),Path(__file__).with_name('seeded_cover_decode.py'),Path(__file__).with_name('shuffle_cover.py')]
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(witness=witness,attempts=attempts,
        coordinates='zero-based raw header-inclusive, shared unknown chart at start, fit E1/W1 [start:50)',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files})))
