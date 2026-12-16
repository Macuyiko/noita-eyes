"""Strengthen the 29-phase projection with reads of different but linked cards."""
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import hashlib
import json
import numpy as np
from private_phase_joint import group_at,basis
from private_period_clock import edges,P
HERE=Path(__file__).resolve().parent

def certificate_for(d,links,ph,b):
    n=len(b);dim=b.shape[1]
    walks={p:np.vstack((np.zeros((1,dim),np.int64),np.cumsum(b[(np.arange(len(d[p]))+o)%n],axis=0)))%P for p,o in ph.items()}
    graph=defaultdict(list)
    for u,t,v,s in links:
        delta=(walks[v[0]][s]-walks[u[0]][t])%P
        graph[u].append((v,delta));graph[v].append((u,-delta))
    done=set()
    for start in graph:
        if start in done:continue
        pos={start:np.zeros(dim,np.int64)};queue=[start]
        for u in queue:
            for v,delta in graph[u]:
                coord=(pos[u]+delta)%P
                if v not in pos:pos[v]=coord;queue.append(v)
                else:assert np.all(pos[v]==coord)
        done.update(pos)
        if len(queue)<2:continue
        reads={tuple((pos[p,c]-walks[p][t])%P):(p,t,c)
               for p in ph for t,c in enumerate(d[p]) if (p,c) in pos}
        for v,read in reads.items():
            for step,row in enumerate(b):
                other=reads.get(tuple((row+v)%P))
                if other is not None:
                    return dict(read=read,other=other,advance_index=step,dimension=dim)
    return None


def main():
    src=HERE.parent/'data/corpus.json';prior=HERE/'private_unit_clock.json';pf=HERE/'private_phase_pairs.json'
    d=json.loads(src.read_bytes())['full'];assert sum(map(len,d.values()))==1036
    w=json.loads(prior.read_bytes())['registered'];pr=json.loads(pf.read_bytes())['records']
    seq=('W1','E2','E1','W4','E5','E4','E3','W3','W2')
    ts=tuple(np.array([(t,s) for t,s in combinations(range(len(d[p])),2) if d[p][t]==d[p][s]],np.int64).reshape(-1,2) for p in seq)
    n=29;groups=[];all_links=[]
    for name,ns,ids in [('west',seq[:3],(0,2,6,7,8)),('east',seq[3:6],(1,3,4,5))]:
        ls=edges({p:d[p] for p in ns},[w[k] for k in ids]);all_links.extend(ls);rs=[]
        for r in pr[name][str(n)]:
            for z in range(n):
                ph={ns[0]:0,ns[1]:r['offset'],ns[2]:z};obj=group_at(ls,ph,n)
                if obj:rs.append((ph,*obj))
        groups.append(rs)
    results=[]
    for wp,we,wn,wb in groups[0]:
        for ep,ee,en,_ in groups[1]:
            for off in range(n):
                eb=np.roll(wb,-off,axis=0);c=basis(ee@eb%P,wb.shape[1])
                if c.shape[1]<=3:continue
                b=wb@c%P;ww=wn@b%P;ew=en@(eb@c%P)%P
                if not(np.all(np.any(ww,axis=1)) and np.all(np.any(ew,axis=1))):continue
                ph={**wp,**{p:(o+off)%n for p,o in ep.items()}}
                certificate=certificate_for(d,all_links,ph,b)
                assert certificate is not None
                results.append(dict(phases=ph,certificate=certificate))
    out=dict(records=results,scope='29-phase linear survivors of dimension >3; all other dimensions handled by private_clock_guard_exact. Positive tests are necessary conditions only.',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prior,pf,Path(__file__),HERE/'private_clock_guard_exact.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
    print(len(results),'forced neighbor certificates')
if __name__=='__main__':main()
