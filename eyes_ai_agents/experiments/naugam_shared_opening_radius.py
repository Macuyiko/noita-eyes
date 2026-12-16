"""Radius in arbitrary initial card transpositions for one shared nine-panel opening."""
import itertools
import json
from hashlib import sha256
from pathlib import Path

def distance(a,b):
    # Partial bijections form paths and cycles. Each component of v vertices needs v-1 swaps.
    parent={};cost=0
    def root(x):
        while x in parent:x=parent[x]
        return x
    for x,y in zip(a,b):
        x,y=root(x),root(y)
        if x!=y:parent[x]=y;cost+=1
    return cost

def swap(w,x,y):
    return tuple(y if c==x else x if c==y else c for c in w)

def solve(ws):
    radius,center=min((max(distance(a,b) for b in ws),a)
        for a in itertools.product(*(sorted(set(col)) for col in zip(*ws))) if len(set(a))==len(a))
    diameter,a,b=max((distance(a,b),a,b) for a,b in itertools.combinations(ws,2))
    lower=(diameter+1)//2;midpoints=None
    if radius!=lower:
        assert diameter==2*lower and radius==lower+1
        moves=list(itertools.combinations(sorted(set(a+b)),2))
        front={a}
        for depth in range(lower):
            front={v for u in front for p,q in moves if distance(v:=swap(u,p,q),b)==diameter-depth-1}
        midpoints=len(front)
        for candidate in sorted(front):
            if all(distance(candidate,z)<=lower for z in ws):
                radius=lower;center=candidate;break
    return dict(radius=radius,center=center,diameter=diameter,midpoints=midpoints)

def physical(center,ws):
    # Pick distinct origin cards via legal Naugam inputs, then rename those cards to the center.
    state=list(range(83));hs=[];orig=[]
    for c in center:
        h=next(h for h in range(41) if state[h] not in orig);hs.append(h);orig.append(state[h])
        j=(h+33)%83;state[h],state[j]=state[j],state[h];state=state[-8:]+state[:-8]
    root=[None]*83
    for i,c in zip(orig,center):root[i]=c
    rest=iter(sorted(set(range(83))-set(center)))
    root=[next(rest) if v is None else v for v in root]
    changes=[]
    for w in ws:
        word=tuple(center);deck=root.copy();ops=[]
        for i,y in enumerate(w):
            x=word[i]
            if x!=y:
                word=swap(word,x,y);deck=list(swap(deck,x,y));ops.append((x,y))
        assert len(ops)==distance(center,w)
        for h,c in zip(hs,w):
            assert deck[h]==c
            j=(h+33)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-8:]+deck[:-8]
        changes.append(ops)
    return dict(master=root,inputs=hs,swaps=changes)

def prefix(a,b):
    return next((t for t,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

if __name__=="__main__":
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',Path(__file__),here/'naugam_private_full_headers.json']
    raw=json.loads(files[0].read_bytes())['full']
    rows=[tuple(w[1:]) for w in raw.values()]
    results=[]
    for n in range(1,10):
        ws=[w[:n] for w in rows];assert all(len(set(w))==n for w in ws)
        ans=solve(ws);ans['physical']=physical(ans['center'],ws);results.append(ans)
    patterns={k:[w.index(c) for c in w[:10]] for k,w in zip(raw,rows)}
    assert len(set(map(tuple,patterns.values())))>1
    groups={}
    saved=json.loads(files[2].read_bytes())['results']
    for group in [('E1','W1'),('E1','W1','E2'),('E4','E5'),('E4','W4','E5')]:
        texts=[raw[name][1:] for name in group]
        end=next((i for i in range(min(map(len,texts))) if len({w[:i+1].index(w[i]) for w in texts})>1),min(map(len,texts)))
        literal=min(prefix(texts[0],w) for w in texts[1:])
        pick=[i for i in range(end) if i==texts[0].index(texts[0][i])]
        uniq=[tuple(w[i] for i in pick) for w in texts]
        ans=solve(uniq);center=ans['center']
        ref=saved[group[0]];deck=ref['deck'].copy();h=ref['heads'][0]
        j=(h+33)%83;deck[j],deck[h]=deck[h],deck[j];deck=deck[-8:]+deck[:-8]
        def transform(source,target,deck):
            for i,y in enumerate(target):
                x=source[i]
                if x!=y:deck=list(swap(deck,x,y));source=swap(source,x,y)
            return deck
        master=transform(uniq[0],center,deck)
        for word,u in zip(texts,uniq):
            d=transform(center,u,master.copy())
            for i,h in enumerate(ref['heads'][1:1+end]):
                assert d[h]==word[i];j=(h+33)%83;d[j],d[h]=d[h],d[j];d=d[-8:]+d[:-8]
        groups['/'.join(group)]=dict(literal=literal,max_equal_inputs=end,minimum_radius=ans['radius'],master=master,center=center,heads=ref['heads'][1:1+end])
    print({k:(v['literal'],v['max_equal_inputs'],v['minimum_radius']) for k,v in groups.items()})
    heads=[r[0] for r in raw.values()]
    variants=[]
    for pivot in range(83):
        rel=[swap(w,pivot,h) for h,w in zip(heads,rows)]
        gains=[prefix(rel[i],rel[j])-prefix(rows[i],rows[j]) for i,j in itertools.combinations(range(9),2)]
        variants.extend(gains)
    print([a['radius'] for a in results],results[7]['midpoints'],patterns,'max pivot gain',max(variants))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,groups=groups,ten_cell_patterns=patterns,fixed_pivot_changes={g:variants.count(g) for g in sorted(set(variants))},coordinates="Raw1 common starting input sequence hypothesis; independent arbitrary swaps of physical cards per panel from common master before first body input. Radius counts maximum swaps required in any panel, not total. Previously exposed.",hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in files}),indent=1))


