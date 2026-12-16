"""Intersect private-phase clock constraints before fitting card positions."""
from collections import defaultdict,deque
from itertools import combinations
from pathlib import Path
import hashlib
import json
import numpy as np
from private_period_clock import edges,analyze,reduce_rows,P,INV
from private_phase_pairs import shifted

HERE=Path(__file__).resolve().parent

def equations(links,period):
    # Edge weights are linear forms in the period advances. Cycle sums must
    # vanish. Two distinct cards in the same component/panel must be apart.
    clock=np.zeros((1+max(max(t,s) for _,t,_,s in links),period),dtype=np.int64)
    for t in range(1,len(clock)):
        clock[t]=clock[t-1];clock[t,(t-1)%period]+=1
    adj=defaultdict(list)
    for u,t,v,s in links:
        delta=clock[s]-clock[t]
        adj[u].append((v,delta));adj[v].append((u,-delta))
    done=set();eq=[];neq=[]
    for start in adj:
        if start in done:continue
        pos={start:np.zeros(period,dtype=np.int64)}
        q=deque([start])
        while q:
            u=q.popleft()
            for v,w in adj[u]:
                d=(pos[u]+w)%P
                if v not in pos:
                    pos[v]=d;q.append(v)
                elif np.any(d!=pos[v]):
                    eq.append((d-pos[v])%P)
        done.update(pos)
        neq.extend((pos[u]-pos[v])%P for u,v in combinations(pos,2) if u[0]==v[0])
    eq=np.array(eq,dtype=np.int64).reshape(-1,period)
    k=len(reduce_rows(eq,INV,P))
    return eq[:k].copy(),np.array(neq,dtype=np.int64).reshape(-1,period)

def basis(eqs,n):
    m=eqs.copy()
    cols=reduce_rows(m,INV,P)
    free=sorted(set(range(n))-set(cols))
    b=np.zeros((n,len(free)),dtype=np.int64)
    b[free,np.arange(len(free))]=1
    b[cols]=-m[:len(cols),free]%P
    return b

def group_at(links,phases,n):
    eq,neq=equations(shifted(links,phases),n)
    b=basis(eq,n)
    return (eq,neq,b) if np.all(np.any(neq@b%P,axis=1)) else None

def main():
    source=HERE.parent/'data/corpus.json'
    prior=HERE/'private_unit_clock.json'
    pairs=HERE/'private_phase_pairs.json'
    windows=json.loads(prior.read_bytes())['registered']
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    pre=json.loads(pairs.read_bytes())['records']
    def make(names,ids):return edges({p:data[p] for p in names},[windows[i] for i in ids])
    east=make(('W4','E5','E4'),(1,3,4,5))
    west=make(('W1','E2','E1'),(0,2,6,7,8))
    results={}
    for n in range(17,36):
        feasible=[]
        for name,links,second,third in [('west',west,'E2','E1'),('east',east,'E5','E4')]:
            records=[]
            for rec in pre[name][str(n)]:
                for z in range(n):
                    phases={second:rec['offset'],third:z}
                    obj=group_at(links,phases,n)
                    if obj:records.append((phases,*obj))
            feasible.append(records)
            if not records:break
        live=[]
        tested=0
        if len(feasible)==2:
            for wp,we,wn,wb in feasible[0]:
                for ep,ee,en,_ in feasible[1]:
                    for off in range(n):
                        tested+=1
                        # Rotating the physical origin of the entire east
                        # clock is equivalent to rotating the step vector.
                        east_b=np.roll(wb,-off,axis=0)
                        common=basis(ee@east_b%P,wb.shape[1])
                        b=wb@common%P
                        if (np.all(np.any(wn@b%P,axis=1)) and
                            np.all(np.any(en@(east_b@common%P)%P,axis=1))):
                            live.append(dict(west=wp,east=ep,east_offset=off,dimension=b.shape[1]))
                            break
                    if live:break
                if live:break
        results[n]=dict(trio_counts=[len(v) for v in feasible],tested=tested,first=live)
        print(n,results[n],flush=True)
        if live:break
    out=dict(records=results,scope='Raw openings within each trio; all nine N1674 ties; no inter-trio opening constraints yet. Exhaustive through first necessary survivor; common step vector, arbitrary class-free private phases.',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,pairs,Path(__file__),HERE/'private_period_clock.py',HERE/'private_phase_pairs.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
if __name__=='__main__':main()
