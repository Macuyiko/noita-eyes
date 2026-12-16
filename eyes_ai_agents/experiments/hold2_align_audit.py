import json,hashlib,itertools
from pathlib import Path
from functools import lru_cache
src=Path(__file__)
p=src.with_name('hold2_align.json')
r=json.loads(p.read_bytes())
corp=src.parents[1]/'data/corpus.json'
D=json.loads(corp.read_bytes())['full']
T={}
for k,row in D.items():
    slots=list(range(83));slots[row[1]]=None
    hidden=row[1]
    for i,c in enumerate(row[2:],2):
        j=slots.index(c);T[k,i]=j
        slots[j]=hidden;hidden=c
G={};weak=set()
for k,(a,i,b,j,n) in r['windows'].items():
    G[k]=[(T[a,i+t],T[b,j+t]) for t in range(n)]
    pairs=list(zip(D[a][i:i+n],D[b][j:j+n]))
    weak.update((k,t)for t,e in enumerate(pairs) if pairs.count(e)>1)
assert len(weak)==60
assert [G[k][i] for k,i in [('H3',11),('H3',19),('W1S',14),('W1S',23)]]==[(67,78),(44,79),(44,46),(79,78)]
@lru_cache(None)
def impossible(cut):
    # Symbolic spanning forest. Test every relative shift without unit normalization.
    adj={}
    for j,(k,l,u) in enumerate(cut):
        for x,y in G[k][l:u]:
            for a,b,sign in [(x,y,1),(y,x,-1)]:
                adj.setdefault(a,[]).append((b,sign*(1-j),sign*j))
    eq=set();ne=set();coord={}
    for v in adj:
        if v in coord:continue
        coord[v]=(0,0);nodes=[v]
        for x in nodes:
            a,b=coord[x]
            for y,s,t in adj[x]:
                if y not in coord:coord[y]=(a+s,b+t);nodes.append(y)
                else:eq.add((a+s-coord[y][0],b+t-coord[y][1]))
        for x,y in itertools.combinations(nodes,2):
            ne.add((coord[x][0]-coord[y][0],coord[x][1]-coord[y][1]))
    for x in range(82):
        for y in range(82 if len(cut)>1 else 1):
            if all((a*x+b*y)%82==0 for a,b in eq) and all((a*x+b*y)%82 for a,b in ne):return False
    return True
def cover(z):
    sets=[]
    for c in z['cuts']:
        assert impossible(tuple(map(tuple,c)))
        choices={(k,i)for k,l,u in c for i in range(l,u)if not z['weak'] or (k,i)not in weak}
        assert choices and all(i>=z['start'] for k,i in choices)
        sets.append(choices)
    hit={x:sum(1<<j for j,s in enumerate(sets) if x in s)for x in set.union(*sets)}
    @lru_cache(None)
    def minimum(bits):
        if not bits:return 0
        s=min((s for j,s in enumerate(sets) if bits>>j&1),key=len)
        return 1+min(minimum(bits&~m)for m in {hit[x] for x in s})
    n=minimum((1<<len(sets))-1)
    assert n==z['minimum']
    parts=[]
    for k,L in z['ed'].items():
        l=z['start']
        for u in L+[len(G[k])]:
            if l<u:parts.append((k,l,u))
            l=u+1
    assert all(not impossible(c) for size in (1,2)for c in itertools.combinations(parts,size))
    return n
print([cover(z)for z in r['results']])
for key,t in r['trims'].items():
    for i in range(1,t+1):
        assert impossible(tuple((k,i,len(G[k])-i)for k in key.split('+')))==(i<t)
print('Independent checks pass')
src.with_suffix('.json').write_text(json.dumps({x.name:hashlib.sha256(x.read_bytes()).hexdigest()for x in [p,src,corp]},indent=2))
