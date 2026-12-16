"""Input support required by arbitrary common-clock permutations, without alignment ties."""
from hashlib import sha256
from pathlib import Path
import random,json
from itertools import permutations

def options(times,n):
    return [[sum(1<<j for j in {(pos-t)%n for t in v}) for pos in range(n)] for v in times]

def bound(groups,n):
    if n==1:return 1
    # In any feasible cycle, each of its n labels can coexist with n-1 others.
    costs=[[min((a[0]|z).bit_count() for z in b[1:]) if i!=j else a[0].bit_count()
            for j,b in enumerate(groups)] for i,a in enumerate(groups)]
    live=set(range(len(groups)))
    minimum=n
    while len(live)>=n:
        cost,x=max((sorted(costs[i][j] for j in live)[n-1],i) for i in live)
        minimum=min(minimum,cost)
        live.remove(x)
    return minimum

def place(groups,n,cap,budget):
    # At most len(groups)-n labels may be assigned to other cycles.
    order=sorted(range(len(groups)),key=lambda i:-groups[i][0].bit_count())
    nodes=0
    def dfs(i,skip,occupied,read):
        nonlocal nodes
        nodes+=1
        if nodes>budget:return 'unknown'
        if i==len(groups):return 'possible'
        if read.bit_count()==cap:
            # Even ignoring collisions, each remaining label needs one compatible rank.
            missing=sum(not any(z&~read==0 for z in groups[x]) for x in order[i:])
            return 'possible' if missing<=skip else None
        if skip:
            hit=dfs(i+1,skip-1,occupied,read)
            if hit:return hit
        for pos,z in enumerate(groups[order[i]]):
            if occupied>>pos&1 or (read|z).bit_count()>cap:continue
            hit=dfs(i+1,skip,occupied|(1<<pos),read|z)
            if hit:return hit
            if not occupied:break
        return None
    status=dfs(0,len(groups)-n,0,0) or 'excluded'
    return status,nodes

def main():
    path=Path(__file__);corpus=path.parent.parent/'data/corpus.json'
    data=json.loads(corpus.read_bytes())['full']
    times=[{i for row in data.values() for i,c in enumerate(row[1:]) if c==x} for x in range(83)]
    rng=random.Random(2086)
    for _ in range(25):
        n=rng.randrange(2,7)
        g=options([{rng.randrange(10) for _ in range(3)} for x in range(7)],n)
        def size(ring):
            bits=0
            for i,x in enumerate(ring):bits|=g[x][i]
            return bits.bit_count()
        actual=min(map(size,permutations(range(7),n)))
        assert bound(g,n)<=actual and place(g,n,actual,100000)[0]=='possible'
    costs=[0]+[bound(options(times,n),n) for n in range(1,84)]
    best=[0]+[1000]*83;out={}
    for n in range(1,84):
        for j in range(n,84):best[j]=min(best[j],costs[n]+best[j-n])
        limit=37-best[83-n]
        if limit<costs[n]:status,nodes='excluded',0
        else:status,nodes=place(options(times,n),n,limit,30000)
        out[n]=dict(status=status,nodes=nodes,cap=limit,other_lower=best[83-n])
    print({k:[n for n,v in out.items() if v['status']==k] for k in ('unknown','possible','excluded')})
    path.with_suffix('.json').write_text(json.dumps(dict(costs=costs,results=out,seed=2086,coordinates='raw zero-based header-inclusive; common raw1 reset',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (path,corpus)}),indent=1))

if __name__=='__main__':main()
