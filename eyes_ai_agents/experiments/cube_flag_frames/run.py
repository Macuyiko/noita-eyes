import hashlib
import itertools as it
import json
import random
import time
from collections import Counter
from functools import lru_cache
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
WORDS=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33)]

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(name,x): (HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def geometry():
    planes=sorted({tuple(sorted((a,a^u,a^v,a^u^v)))
                   for a in range(8) for u in range(1,8)
                   for v in range(1,8) if u!=v})
    assert len(planes)==14
    flags=[(line,plane) for plane in planes for line in it.combinations(plane,2)]
    index={f:i for i,f in enumerate(flags)}
    maps=[]; actions=[]
    for a,b,c in it.permutations(range(1,8),3):
        linear=tuple((a if x&1 else 0)^(b if x&2 else 0)^(c if x&4 else 0) for x in range(8))
        if len(set(linear))!=8: continue
        for t in range(8):
            p=tuple(x^t for x in linear)
            maps.append(p)
            actions.append(tuple(index[(tuple(sorted(p[x] for x in line)),
                                        tuple(sorted(p[x] for x in plane)))] for line,plane in flags))
    assert len(set(maps))==len(set(actions))==1344
    return flags,maps,actions

def shape(edges,n):
    m=dict(edges); back={v:k for k,v in edges}
    assert len(m)==len(back)==len(set(edges))
    nodes=set(m)|set(back); done=set(); paths=[]; cycles=[]
    for root in sorted(nodes-set(back)):
        x=root; length=1; done.add(x)
        while x in m: x=m[x]; done.add(x); length+=1
        paths.append(length)
    for root in sorted(nodes-done):
        if root in done: continue
        x=root; length=0
        while x not in done: done.add(x); length+=1; x=m[x]
        cycles.append(length)
    paths.extend([1]*(n-len(nodes)))
    return tuple(sorted(cycles)),tuple(sorted(paths,reverse=True))

def signature(p):
    return shape(list(enumerate(p)),len(p))[0]

@lru_cache(None)
def pack(items,bins):
    if not items: return True
    if not bins or items[0]>bins[0] or sum(items)>sum(bins): return False
    item=items[0]; previous=-1
    for j,cap in enumerate(bins):
        if cap==previous: continue
        previous=cap
        if cap<item: continue
        remaining=list(bins); remaining[j]-=item
        if pack(items[1:],tuple(sorted((x for x in remaining if x),reverse=True))): return True
    return False

@lru_cache(None)
def extends(cycles,paths,sig):
    free=list(sig)
    for k in cycles:
        if k not in free: return False
        free.remove(k)
    return pack(paths,tuple(sorted(free,reverse=True)))

def traces(rows):
    out=[]
    for row in rows:
        locations=list(range(1,84)); blank=0; history=[]
        for c in row:
            target=locations[c]; history.append((blank,target)); locations[c]=blank; blank=target
        out.append(history)
    return out

def target_maps(raw,h):
    trace=traces([row[h:] for row in raw]); maps=[]
    for a,u,b,v,n in WORDS:
        edges=set()
        for j in range(n): edges.update(zip(trace[a][u-h+j],trace[b][v-h+j]))
        assert len(dict(edges))==len({v for _,v in edges})==len(edges)
        maps.append(sorted(edges))
    return maps

def main():
    start=time.monotonic(); cp=ROOT/'data/corpus.json'
    assert digest(cp)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    corpus=json.loads(cp.read_bytes()); raw=[corpus['full'][n] for n in corpus['names']]
    assert sum(map(len,raw))==1036
    flags,pointmaps,actions=geometry(); counts=Counter(signature(p) for p in actions)
    target=[]; source_count=0
    chart=list(range(84)); random.Random(844000).shuffle(chart)
    inverse=[chart.index(x) for x in range(84)]
    for h in range(3):
        for wi,edges in enumerate(target_maps(raw,h)):
            cycles,paths=shape(edges,84)
            allowed=[dict(cycles=list(sig),multiplicity=count) for sig,count in sorted(counts.items()) if extends(cycles,paths,sig)]
            target.append(dict(offset=h,word=wi,edges=edges,cycles=cycles,paths=paths,
                               allowed_types=allowed,allowed_elements=sum(r['multiplicity'] for r in allowed)))
            domains=[a for a,b in edges]
            for p in actions:
                generated=[(a,inverse[p[chart[a]]]) for a in domains]
                c,s=shape(generated,84)
                assert extends(c,s,signature(p)); source_count+=1
    result=dict(words_raw=WORDS,positions=len(flags),group_order=len(actions),
                cycle_types=[dict(cycles=list(sig),multiplicity=count) for sig,count in sorted(counts.items())],
                target=target,positive_restrictions=source_count,seconds=time.monotonic()-start,
                hashes={str(p.relative_to(ROOT)):digest(p) for p in [cp,HERE/'PLAN.md',HERE/'run.py']})
    save('result.json',result)
    for r in target: print('OFFSET',r['offset'],'WORD',r['word'],'ELEMENTS',r['allowed_elements'],'TYPES',len(r['allowed_types']),flush=True)
    print('SOURCE',source_count,'SECONDS',result['seconds'],flush=True)

if __name__=='__main__': main()
