"""Falsify individual plaintext alignments for the six-step guarded wheel."""
from collections import defaultdict
from itertools import combinations,product
from pathlib import Path
import hashlib
import json

HERE=Path(__file__).resolve().parent

def failure(data,window,phases):
    p,t,q,s,n=window
    phase={};times=defaultdict(list)
    for panel,z in phases.items():
        slot=0
        for i,card in enumerate(data[panel]):
            phase[panel,i]=slot
            times[panel,card].append(i)
            slot=(slot+(1 if (i+z)%6==0 else -1))%83
        for (r,card),occ in times.items():
            if r==panel:
                for a,b in combinations(occ,2):
                    if (phase[r,a]-phase[r,b])%83 in (1,82):
                        return ['one-card repeat',r,card,a,b]
    graph=defaultdict(list)
    for i in range(n):
        u=(p,data[p][t+i]);v=(q,data[q][s+i]);delta=phase[q,s+i]-phase[p,t+i]
        graph[u].append((v,delta));graph[v].append((u,-delta))
    done=set()
    for start in graph:
        if start in done:continue
        pos={start:0};queue=[start]
        for u in queue:
            for v,delta in graph[u]:
                z=(pos[u]+delta)%83
                if v not in pos:
                    pos[v]=z;queue.append(v)
                elif pos[v]!=z:return ['inconsistent deck positions',v]
        if len({(u[0],x) for u,x in pos.items()})!=len(pos):return ['coincident cards',queue]
        reads={(x-phase[u[0],i])%83:(u[0],i,u[1]) for u,x in pos.items() for i in times[u]}
        for h,a in reads.items():
            if (h+1)%83 in reads:return ['neighboring required heads',a,reads[(h+1)%83]]
        done.update(pos)
    return None

def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'private_unit_clock.json'
    data=json.loads(source.read_bytes())['full']
    assert sum(map(len,data.values()))==1036
    records=[]
    for win in json.loads(prior.read_bytes())['registered']:
        p,t,q,s,n=win;names=sorted({p,q})
        phases=[dict(zip(names,ph)) for ph in product(range(6),repeat=len(names))]
        live=[ph for ph in phases if failure(data,win,ph) is None]
        record=dict(window=win,phases_passing=live)
        if not live:
            for k in range(1,n+1):
                for i in range(n-k+1):
                    sub=[p,t+i,q,s+i,k]
                    reasons=[failure(data,sub,ph) for ph in phases]
                    if all(reasons):break
                else:continue
                record.update(shortest=sub,reasons=reasons)
                break
        records.append(record)
    # A passage with identical decoded positions must pass the actual key phases.
    path=HERE/'private_clock_six_heads.json'
    witness=json.loads(path.read_bytes())['witnesses']['37']
    key=witness['key']
    for p,row in witness['inputs'].items():
        for q,other in witness['inputs'].items():
            for t in range(len(row)-1):
                for s in range(len(other)-1):
                    if (p,t)!=(q,s) and row[t:t+2]==other[s:s+2]:
                        assert failure(data,(p,t,q,s,2),{k:key['phases'][k] for k in (p,q)}) is None
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(records=records,scope='Every named window tested separately as a PT equality; no shared opening assumption. Full physical repeat and reachability checks internal to linked cards, all corpus exposed.',hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,path,Path(__file__))})))
    print([r.get('shortest') for r in records])
if __name__=='__main__':main()
