"""Independent small-wheel oracle, using only physical list shifts."""
from pathlib import Path
from hashlib import sha256
from itertools import permutations
from contextlib import redirect_stdout
import io,random,json
import trigger_physical as sat

def fits(deck,rows,gap,maximum,edges):
    seen={0}
    reads={}
    for k,row in rows.items():
        wheel=list(deck)
        flags=[]
        for i,c in enumerate(row[1:],1):
            u=wheel.index(c)
            reads[k,i]=u
            seen.add(u)
            flags.append(int(u==0))
            if sum(flags[-gap:])>1 or (i>=maximum and not any(flags[-maximum:])):return False
            wheel=wheel[2:]+wheel[:2] if u==0 else wheel[1:]+wheel[:1]
    if any(reads[a]!=reads[b] for a,b in edges):return False
    for a in seen:
        wheel=deck[2:]+deck[:2] if a==0 else deck[1:]+deck[:1]
        if any(deck[a]==wheel[b] for b in seen):return False
    return True

def main():
    rng=random.Random(2091)
    results=[]
    for n in (5,7):
        sat.N=n
        for j in range(60):
            deck=rng.sample(range(n),n)
            rows={};eq=[];last={}
            gap=rng.choice([2,3])
            maximum=rng.choice([5,12,150])
            for k in ('A','B'):
                wheel=deck[:];rows[k]=[0];nxt=rng.randint(1,4)
                for i in range(1,10):
                    u=0 if i==nxt else rng.choice([2,n-1])
                    if not u:nxt+=rng.randint(gap,5)
                    if u in last:eq.append((last[u],(k,i)))
                    last[u]=(k,i)
                    rows[k].append(wheel[u])
                    wheel=wheel[2:]+wheel[:2] if u==0 else wheel[1:]+wheel[:1]
            if j%2:rows['A'][4]=rng.randrange(n)
            if j%3==2:rows['B'][7]=rows['B'][6]
            edges=eq if j%4<2 else []
            expected=any(fits(d,rows,gap,maximum,edges) for d in permutations(range(n)))
            with redirect_stdout(io.StringIO()):
                z=sat.solve((rows,edges,gap,maximum,10000,False,'cadical195'))
            assert z['status']==str(expected)
            if expected:assert fits(sorted(range(n),key=z['ranks'].__getitem__),rows,gap,maximum,edges)
            results.append([n,j,expected,sha256(json.dumps([deck,rows,gap,maximum,edges]).encode()).hexdigest()])
    print(len(results),sum(r[2] for r in results))
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(seed=2091,coordinates='synthetic raw1 common starts',results=results,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,p.with_name('trigger_physical.py')]}),indent=1))
if __name__=='__main__':main()
