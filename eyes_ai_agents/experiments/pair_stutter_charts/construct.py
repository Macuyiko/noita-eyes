"""Complete stutter-compatible chart parametrization, up to card renaming."""
import itertools
import random

def partitions(n,minimum=1):
    if n==0:yield ()
    for k in range(minimum,n+1):
        for rest in partitions(n-k,k):yield (k,)+rest

def templates(n):
    pairs=list(itertools.combinations(range(n),2));index={p:i for i,p in enumerate(pairs)};out=[]
    for cycle_type in partitions(n):
        p=[];offset=0
        for size in cycle_type:
            p.extend(offset+(j+1)%size for j in range(size));offset+=size
        q=[index[tuple(sorted((p[a],p[b])))] for a,b in pairs]
        fixed=[i for i,j in enumerate(q) if i==j];frames=[]
        for s in range(len(q)):
            chain={s,q[s],q[q[s]]}
            if len(chain)!=3:continue
            for t in range(len(q)):
                if q[t]!=t and not chain&{t,q[t]}:frames.append([s,t])
        out.append(dict(type=list(cycle_type),permutation=p,slots=q,fixed=fixed,frames=frames))
    return out

def shape(stutter):
    fixed=sorted(x for x,y in stutter.items() if x==y)
    moving={x:y for x,y in stutter.items() if x!=y}
    chains=[[x,y,moving[y]] for x,y in moving.items() if y in moving and moving[y] not in {x,y}]
    assert len(chains)==1;chain=chains[0]
    rest=[(x,y) for x,y in moving.items() if (x,y) not in list(zip(chain,chain[1:]))]
    assert len(rest)==1;path=list(rest[0])
    assert len(set(chain+path+fixed))==len(chain)+len(path)+len(fixed)
    return fixed,chain,path

def eligible(template,r):return len(template['fixed'])>=r and bool(template['frames'])

def chart(rng,template,aux,total,fixed,chain,path):
    q=template['slots'];positions=[-1]*total;excluded=set(aux)
    labels=[x for x in fixed if x not in excluded];assert eligible(template,len(labels))
    for label,slot in zip(labels,rng.sample(template['fixed'],len(labels))):positions[label]=slot
    s,t=rng.choice(template['frames'])
    for label,slot in zip(chain+path,[s,q[s],q[q[s]],t,q[t]]):positions[label]=slot
    used={x for x in positions if x>=0};free=[x for x in range(total) if x not in excluded and positions[x]<0]
    slots=sorted(set(range(len(q)))-used);rng.shuffle(slots);assert len(slots)==len(free)
    for label,slot in zip(free,slots):positions[label]=slot
    assert sorted(x for x in positions if x>=0)==list(range(len(q)))
    return positions

def valid(positions,stutter,q):
    for a,b in stutter.items():
        if positions[a]<0:
            if positions[b]>=0 or a!=b:return False
        elif positions[b]<0 or q[positions[a]]!=positions[b]:return False
    return True

def normalize(positions,permutation,n):
    # Conjugate each original card cycle to an ascending canonical cycle.
    unseen=set(range(n));cycles=[]
    while unseen:
        first=min(unseen);cycle=[first];v=permutation[first]
        while v!=first:cycle.append(v);v=permutation[v]
        unseen-=set(cycle);cycles.append(cycle)
    cycles.sort(key=lambda c:(len(c),c[0]));rename={};offset=0
    for cycle in cycles:
        for j,old in enumerate(cycle):rename[old]=offset+j
        offset+=len(cycle)
    pairs=list(itertools.combinations(range(n),2));idx={p:i for i,p in enumerate(pairs)}
    result=[idx[tuple(sorted(rename[x] for x in pairs[s]))] if s>=0 else -1 for s in positions]
    return result,[len(c) for c in cycles]

def canonical_chart(positions,n):
    pairs=list(itertools.combinations(range(n),2));index={p:i for i,p in enumerate(pairs)}
    return min(tuple(index[tuple(sorted(p[v] for v in pairs[s]))] if s>=0 else -1 for s in positions) for p in itertools.permutations(range(n)))
