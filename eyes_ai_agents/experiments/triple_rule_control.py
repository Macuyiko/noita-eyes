"""Exact short trigger schedules and full-panel necessary checks for locally fitted rules."""
from collections import Counter
from functools import lru_cache
import hashlib,itertools,json,random
from pathlib import Path
import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import maximum_bipartite_matching
import triple_two_interval_key as engine
from triple_two_intervals import interval_masks,rot
from triple_contiguous_projection import head_shapes
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json';rows=json.loads(src.read_bytes())['full']
catalog=here/'triple_binary_cut.json'
def match(dom):
    return maximum_bipartite_matching(csr_matrix(dom),perm_type='column')
def short(row,key):
    heads=set(key['allowed']);q,=key['B_heads'];sw={int(i):j for i,j in key['swap_map'].items()}
    labels=sorted(set(row))
    for bits in itertools.product(range(2),repeat=len(row)):
        slots=list(range(83));choices={c:set(range(83)) for c in labels}
        for c,bit in zip(row,bits):
            choices[c]&=({slots[q]} if bit else {slots[h] for h in heads if h!=q})
            if not choices[c]:break
            if bit:
                for h,j in sw.items():
                    if h<j:slots[h],slots[j]=slots[j],slots[h]
            slots=slots[-1:]+slots[:-1]
        else:
            matching=match([[i in choices[c] for i in range(83)] for c in labels])
            if min(matching)<0:continue
            root=dict(zip(map(int,matching),labels))
            free=iter(sorted(set(range(83))-set(labels)))
            deck=[root[i] if i in root else next(free) for i in range(83)]
            initial=deck.copy();word=[]
            for c,bit in zip(row,bits):
                h=deck.index(c);word.append(h)
                assert h in heads and (h==q)==bool(bit)
                if h==q:
                    for i,j in sw.items():
                        if i<j:deck[i],deck[j]=deck[j],deck[i]
                deck=deck[-1:]+deck[:-1]
            return dict(root=initial,word=word)
    return None
def domain(row,key):
    heads=set(key['allowed']);q,=key['B_heads'];sw={int(i):j for i,j in key['swap_map'].items()}
    pos=np.arange(83);normal=(pos+1)%83;alt=np.array([(sw.get(i,i)+1)%83 for i in pos])
    within=np.isin(pos,list(heads));trigger=pos==q
    future=np.ones((83,83),bool)
    for c in reversed(row):
        a,b=future[:,normal],future[:,alt]
        prev=a|(b&~trigger)
        prev[c]=within&np.where(trigger,b[c],a[c]);future=prev
    return future
def assess(key):
    mats=[domain(row,key) for row in rows.values()]
    common=np.bitwise_and.reduce(mats)
    return dict(w3=short(rows['W3'][76:83],key),single=[bool(min(match(m))>=0) for m in mats],
                shared=bool(min(match(common))>=0),blocked=np.flatnonzero(~common.any(axis=1)).tolist())
def main():
    masks=[(s,h,sum(1<<j for j in range(83) if h>>(s*j%83)&1)) for s,h in interval_masks()]
    @lru_cache(None)
    def support(shape):
        bits=0
        for i,(_,_,mask) in enumerate(masks):
            possible=mask
            for v in shape:possible&=rot(mask,-v)
            if possible:bits|=1<<i
        return bits
    items=json.loads(catalog.read_bytes())['placements']
    order=list(range(len(items)));random.Random(1451).shuffle(order)
    results=[];attempts=0
    import tempfile
    with tempfile.TemporaryDirectory() as scratch:
        engine.here=Path(scratch)
        for idx in order:
            g=head_shapes(items[idx])
            if g is None:continue
            valid=(1<<len(masks))-1
            for shape in sorted((x|y for x,y in zip(g[-2],g[-1])),key=len,reverse=True):
                if len(shape)>1:valid&=support(tuple(sorted(v-min(shape) for v in shape)))
                if not valid:break
            options=[i for i in range(len(masks)) if valid>>i&1]
            random.Random(idx+1451).shuffle(options)
            for i in options[:2]:
                s,h,m=masks[i]
                attempts+=1
                ans=engine.build(items[idx],{v for v in range(83) if m>>v&1})
                if isinstance(ans,dict):results.append(dict(idx=idx,s=s,mask=h,key=ans,**assess(ans)))
                if attempts>=40:break
            if attempts>=40:break
    print('fits',len(results),'W3',sum(bool(r['w3']) for r in results),'private',sum(all(r['single']) for r in results),'shared',sum(r['shared'] for r in results))
    print(Counter(tuple(n for n,v in zip(rows,r['single']) if not v) for r in results))
    (here/'triple_rule_control.json').write_text(json.dumps(dict(results=results,attempts=attempts,coords='raw0 local late fits; W3[76:83) exact arbitrary entry, full panel per-card common root projection',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,catalog,Path(__file__),here/'triple_two_interval_key.py')})))
if __name__=='__main__':main()
