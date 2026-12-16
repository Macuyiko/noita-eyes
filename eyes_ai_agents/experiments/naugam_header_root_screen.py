"""Joint two-marker root supports and a virtual unswapped shared opening."""
from naugam_pass_budget import here,src,prior,rows,get,matching
from naugam_anchor_pairs import relation,native as pairlib
import numpy as np, itertools,json,random,hashlib
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
A,B,C=33,77,27
def test(data,d,s,expected=None):
    texts=list(data.values());opening=data['E4'][1:21]
    assert opening==data['W4'][1:21]==data['E5'][1:21]
    assert not set(opening)&{A,B,C}
    allslots=set(range(37))
    geometries=[(p,q,t,typ) for p in allslots for q in allslots for t in allslots
                if len({p,q,t})==3 and ((p+d)%83==q or (p+d)%83==t and (t+d)%83==q)
                for typ in [1 if (p+d)%83==q else 2]]
    if not geometries:return dict(geometry=0)
    unary=np.bitwise_and.reduce([get(row,d,s,37) for row in texts])
    def consistent(p,q,t,typ):
        return unary[A,p] and unary[B,q] and unary[C,t]
    geom=[g for g in geometries if consistent(*g)]
    if not geom:return dict(geometry=len(geometries),unary=0)
    axes=(A,B,C)
    pairs={(x,y):relation(texts,d,s,x,y) for x,y in itertools.combinations(axes,2)}
    options=[g for g in geom if all(pairs[x,y][g[i],g[j]] for i,x in enumerate(axes) for j,y in enumerate(axes) if i<j)]
    if not options:return dict(geometry=len(geometries),unary=len(geom),pairs=0)
    other=[c for c in range(83) if c not in axes]
    known={}
    for x in axes:
        known[x]=np.array([relation(texts,d,s,x,y) for y in other])
    shared=[i for i,c in enumerate(other) if c in opening]
    outputs={}
    for typ in sorted({g[3] for g in options}):
        virtual=opening+[77 if typ==1 else 27]
        # At raw1 the virtual deck is the initial deck shifted right once.
        vdom=np.roll(get(virtual,d,s,37),-s,axis=1)
        vp={(x,y):np.roll(relation([virtual],d,s,x,y),(-s,-s),axis=(0,1))
            for x,y in itertools.combinations(axes,2)}
        va={x:np.array([np.roll(relation([virtual],d,s,x,y),(-s,-s),axis=(0,1))
                        for y in other]) for x in axes}
        models=[]
        for p,q,t,tag in options:
            if tag!=typ:continue
            g=(p,q,t)
            if not all(vdom[x,i] for x,i in zip(axes,g)):continue
            if not all(vp[x,y][g[i],g[j]] for i,x in enumerate(axes) for j,y in enumerate(axes) if i<j):continue
            mask=unary[other]&vdom[other]
            for x,i in zip(axes,g):mask &= known[x][:,i]&va[x][:,i]
            mask[:,list(g)]=0
            for i in g:mask[shared,(i+d)%83]=0
            if not mask.any(axis=1).all():continue
            if expected is not None and tuple(expected.index(x) for x in axes)==g:
                assert all(mask[j,expected.index(c)] for j,c in enumerate(other))
            if matching(mask):models.append(g)
        outputs[typ]=models
    if expected is not None:assert tuple(expected.index(x) for x in axes) in list(itertools.chain.from_iterable(outputs.values()))
    return dict(geometry=len(geometries),unary=len(geom),pairs=len(options),models=outputs)
def plant():
    rng=random.Random(1448)
    witness=here/'naugam_header_fork_deck.json'
    for case in json.loads(witness.read_bytes())['cases']:
        d,s=case['D'],case['S'];w=case['witness'];data={}
        for n,row in rows.items():
            prefix=w['streams'].get(n,[])
            deck=w['root'].copy();ct=[]
            for h in prefix+[rng.randrange(37) for _ in range(len(row)-len(prefix))]:
                ct.append(deck[h]);j=(h+d)%83;deck[h],deck[j]=deck[j],deck[h];deck=deck[-s:]+deck[:-s]
            data[n]=ct
        test(data,d,s,w['root'])
if __name__=='__main__':
    plant()
    pairs=json.loads(prior.read_bytes())['pairs']
    def worker(pair):return dict(d=pair[0],s=pair[1],**test(rows,*pair))
    with ThreadPoolExecutor(max_workers=8) as pool:results=list(pool.map(worker,pairs))
    for f in ['geometry','unary','pairs','models']:
        print(f,sum(bool(any(r.get(f,{}).values())) if f=='models' else bool(r.get(f)) for r in results))
    print('D33S8',[(k,len(v)) for r in results if (r['d'],r['s'])==(33,8) for k,v in r.get('models',{}).items()])
    out=dict(results=results,coords='full raw0 all nine common root K37; hypothesis E4/W4/E5 common raw[1:21) and E4/E5 common raw21, other heads free',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prior,pairlib,Path(__file__),here/'naugam_pass_budget.py',here/'naugam_header_fork_deck.json')})
    (here/'naugam_header_root_screen.json').write_text(json.dumps(out))
