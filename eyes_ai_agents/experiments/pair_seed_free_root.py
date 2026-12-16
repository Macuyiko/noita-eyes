"""Resolve a chart with any common initial order by branching on slot comparisons."""
import itertools,json,random
from pathlib import Path
from hashlib import sha256
from pair_seed_calendar import SRC,PANEL_ORDER,EDGES,rng,shuffled
import sys
sys.setrecursionlimit(5000)

def chart_for(seed,direction):
    order=shuffled(83,rng(seed))
    return order if direction==0 else [order.index(i) for i in range(83)]


def solve(rows,chart,start,cap):
    # All rows restart at the same pivot; physical slot tokens are named
    # by the cards there at reset. 'less[a]' lists tokens greater than a.
    panels=[[EDGES[chart[c]] for c in r[start:] if chart[c]<78] for r in rows]
    total=sum(map(len,panels))
    nodes=0
    class Limit(Exception):pass
    def advance(i,less):
        nonlocal nodes
        nodes+=1
        if nodes>cap:raise Limit
        if i==total:
            return [initial]+sorted((x for x in range(13) if x!=initial),key=lambda x:-less[x].bit_count())
        # Propagate comparisons forced by either the current partial order
        # or the next pair in a panel. Only branch when neither chooses a side.
        best=None
        for j,reads in enumerate(panels):
            k=cursor[j]
            if k==len(reads):continue
            a,b=reads[k];pivot=pivots[j]
            if pivot==a or pivot==b:return None
            pos=positions[j];pa,pb=pos[a],pos[b]
            following=reads[k+1] if k+1<len(reads) else ()
            options=[(lo,hi,lt,ht) for lo,hi,lt,ht in [(a,b,pa,pb),(b,a,pb,pa)]
                     if lo not in following and not (less[ht]>>lt&1)]
            if not options:return None
            score=(len(options),-(len(reads)-k))
            if best is None or score<best[0]:best=(score,j,options)
        _,j,options=best
        pos=positions[j];pivot=pivots[j]
        cursor[j]+=1
        for lo,hi,lt,ht in options:
            if less[ht]>>lt&1:continue
            updated=less
            if not (less[lt]>>ht&1):
                updated=less.copy()
                mask=(1<<ht)|less[ht]
                for z in range(13):
                    if z==lt or less[z]>>lt&1:updated[z]|=mask
            pos[pivot],pos[hi],pos[lo]=ht,lt,initial
            pivots[j]=lo
            result=advance(i+1,updated)
            pos[pivot],pos[hi],pos[lo]=initial,ht,lt
            pivots[j]=pivot
            if result is not None:
                cursor[j]-=1
                return result
        cursor[j]-=1
        return None
    try:
        for initial in range(13):
            cursor=[0]*len(rows)
            pivots=[initial]*len(rows)
            positions=[list(range(13)) for r in rows]
            result=advance(0,[0]*13)
            if result is not None:return 'sat',nodes,result
    except Limit:return 'unknown',nodes,None
    return 'unsat',nodes,None


def main():
    from pair_seed_reference_check import read
    p=json.loads(SRC.read_bytes())['full'];rows=[p[k] for k in PANEL_ORDER]
    pr=random.Random(20381)
    calibration=[]
    for seed in range(8):
        chart=chart_for(seed,seed%2);root=pr.sample(range(13),13);plant=[]
        for r in rows:
            d=root.copy();out=[]
            for _ in r:
                cmd=pr.randrange(71)
                if cmd<66:
                    a,b=list(itertools.combinations(range(1,13),2))[cmd]
                    v=EDGES.index(tuple(sorted((d[a],d[b]))))
                    d[0],d[a],d[b]=d[a],d[b],d[0]
                else:v=78+cmd-66
                out.append(chart.index(v))
            plant.append(out)
        s,n,fit=solve(plant,chart,0,8000000)
        assert s=='sat' and all(read(r,0,chart,fit)==len(r) for r in plant),(seed,s,n,fit,root)
        print("plant",seed,s,n,flush=True)
        calibration.append(dict(seed=seed,nodes=n,fit=fit,root=root))
    # Tiny independent oracle using only four active cards. The other
    # eight are never selected. Their relative order is immaterial, but
    # an inactive initial pivot may feed into an active slot.
    test_chart=list(range(83));fixtures=0
    for _ in range(40):
        obs=[[EDGES.index(tuple(sorted(pr.sample(range(4),2)))) for _ in range(6)] for _ in range(2)]
        brute=False
        for piv in range(5):
            cards=sorted(set(range(4))-{piv})
            for ordering in itertools.permutations(cards):
                root=[piv,*ordering]+sorted(set(range(13))-{piv,*ordering})
                if all(read(r,0,test_chart,root)==len(r) for r in obs):brute=True;break
            if brute:break
        assert (solve(obs,test_chart,0,50000)[0]=='sat')==brute
        fixtures+=1
    results=[]
    for seed in [*range(256),1792547164]:
        for direction in (0,1):
            chart=chart_for(seed,direction)
            for start in (0,1):
                status,n,root=solve(rows,chart,start,50000)
                if root:assert all(read(r,start,chart,root)==len(r)-start for r in rows)
                results.append(dict(seed=seed,direction=direction,start=start,status=status,nodes=n,root=root))
    from collections import Counter
    print(Counter(r['status'] for r in results),max(r['nodes'] for r in results))
    out=dict(results=results,controls=calibration,tiny_oracles=fixtures,seed=20381,scope='Raw0/raw1 full nine, one arbitrary common permutation at reset. 50000 branch nodes per actual case, capped cases unresolved.',
             hashes={f.name:sha256(f.read_bytes()).hexdigest() for f in (SRC,Path(__file__),Path(__file__).with_name('pair_seed_calendar.py'),Path(__file__).with_name('pair_seed_reference_check.py'))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))

if __name__=='__main__':main()
