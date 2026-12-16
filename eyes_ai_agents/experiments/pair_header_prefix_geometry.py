"""Common input prefixes after two pair-pivot headers: exact relative-map embedding."""
import json
from hashlib import sha256
from pathlib import Path
from itertools import combinations
from functools import lru_cache
import random

EDGES=list(combinations(range(13),2))
INDEX={e:i for i,e in enumerate(EDGES)}


def deck(move):
    d=list(range(13))
    if move:
        a,b=move
        d[0],d[a],d[b]=d[a],d[b],d[0]
    return d


def geometry(first,second):
    da,db=deck(first),deck(second)
    perm={a:b for a,b in zip(da,db)}
    g=[INDEX[tuple(sorted((perm[a],perm[b])))] for a,b in EDGES]+list(range(78,83))
    h=lambda m,aux:INDEX[tuple(sorted(m))] if m else aux
    return g,h(first,78),h(second,79)


def cases():
    yield 'both_aux',None,None
    yield 'aux_normal',None,(1,2)
    yield 'normal_aux',(1,2),None
    # Gauge the first oriented pair to (1,2), then rename unused vertices.
    for second in [(1,3),(3,1),(2,3),(3,2),(3,4)]:
        yield 'normal_'+''.join(map(str,second)),(1,2),second


def fits(left,right,g,h1,h2,aux=None):
    # Assign chart images to connected paths/cycles under the relative permutation.
    f=dict(zip(left[1:],right[1:]))
    if len(set(f.values()))!=len(f) or any(f[x]!=y for x,y in zip(left[1:],right[1:])):
        return False
    pinned={left[0]:h1,right[0]:h2}
    rev={v:k for k,v in pinned.items()}
    active=set(f)|set(f.values())|set(pinned)
    todo=active.copy()
    starts=sorted(active-set(f.values()))
    components=[]
    while todo:
        root=starts.pop() if starts else min(todo)
        if root not in todo:continue
        path=[]
        c=root
        while c in todo:
            path.append(c)
            todo.remove(c)
            if c not in f:break
            c=f[c]
        cycle=path[-1] in f
        choices=set()
        for v in range(83):
            mask=0
            x=v
            for label in path:
                if (aux is not None and (label in aux)!=(x>=78)) or mask>>x&1 or pinned.get(label,x)!=x or rev.get(x,label)!=label:break
                mask|=1<<x
                x=g[x]
            else:
                if not cycle or x==v:choices.add(mask)
        if not choices:return False
        components.append(sorted(choices))
    # Singleton fixed-point domains have a common pool, reserved pins already
    # filtered. Match indistinguishable one-slot readers last by a count.
    components.sort(key=lambda opts:(len(opts),-opts[0].bit_count()))
    @lru_cache(None)
    def visit(i,used):
        if i==len(components):return True
        opts=components[i]
        if opts[0].bit_count()==1 and all(o==opts for o in components[i:]):
            return sum(not (used & m) for m in opts)>=len(components)-i
        return any(not (m&used) and visit(i+1,used|m) for m in opts)
    return visit(0,0)


def controls():
    rng=random.Random(2034)
    for name,first,second in cases():
        g,h1,h2=geometry(first,second)
        chart=rng.sample(range(83),83)
        a,b=deck(first),deck(second)
        l,r=[chart[h1]],[chart[h2]]
        for _ in range(36):
            i,j=rng.sample(range(1,13),2)
            for d,seq in [(a,l),(b,r)]:
                seq.append(chart[INDEX[tuple(sorted((d[i],d[j])))]] )
                d[0],d[i],d[j]=d[i],d[j],d[0]
        assert fits(l,r,g,h1,h2)


def main():
    controls()
    src=Path('data/corpus.json')
    p=json.loads(src.read_bytes())['full']
    out={}
    for a,b in combinations(p,2):
        l,r=p[a],p[b]
        literal=next(i for i in range(1,min(len(l),len(r))) if l[i]!=r[i])-1
        record={}
        for name,first,second in cases():
            geom=geometry(first,second)
            lo,hi=0,min(len(l),len(r))
            while lo+1<hi:
                mid=(lo+hi)//2
                if fits(l[:mid+1],r[:mid+1],*geom):lo=mid
                else:hi=mid
            record[name]=lo
        out[a+'/'+b]=dict(literal=literal,maxima=record)
    print([(k,v['literal'],max(v['maxima'].values()),v['maxima']) for k,v in out.items() if v['literal']>=18])
    print('extends',sum(max(v['maxima'].values())>v['literal'] for v in out.values()))
    report=dict(results=out,seed=2034,physical_controls=8,coords='Raw0 headers; counts from raw1. Exact partial relative-chart embedding only. Private per-pair chart; either header orientation; arbitrary five static, no further plaintext/equality/guard. All exposed.',
                hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(report,indent=1))


if __name__=='__main__':
    main()
