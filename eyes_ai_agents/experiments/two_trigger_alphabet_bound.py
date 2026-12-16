"""Read-set lower bounds over every normalized two-trigger one-flank alternative."""
from collections import Counter,defaultdict
from itertools import product
from pathlib import Path
import hashlib
import json
import numpy as np
from numba import njit
from private_period_clock import edges,P
from two_trigger_flank_grid import projection,filter_configs

HERE=Path(__file__).resolve().parent

def component_forms(data,links,locations):
    readings={}
    for p,row in data.items():
        t=np.zeros((len(row),len(locations)+1),np.int64)
        t[:,0]=np.arange(len(row))
        for j,(q,u) in enumerate(locations,1):
            if p==q:t[u+1:,j]=1
        readings[p]=t
    adj=defaultdict(list)
    for p,t,q,s in links:
        u,v=(p,data[p][t]),(q,data[q][s])
        delta=readings[q][s]-readings[p][t]
        adj[u].append((v,delta));adj[v].append((u,-delta))
    coords={};parts={};ordinal=0
    for p,row in data.items():
        for c in row:
            start=(p,c)
            if start in parts:continue
            coords[start]=np.zeros(len(locations)+1,np.int64);parts[start]=ordinal;queue=[start]
            for u in queue:
                for v,delta in adj[u]:
                    if v not in parts:
                        coords[v]=coords[u]+delta;parts[v]=ordinal;queue.append(v)
            ordinal+=1
    cells=[(p,t) for p,row in data.items() for t in range(len(row))]
    forms=np.array([coords[p,data[p][t]]-readings[p][t] for p,t in cells])%P
    groups=np.array([parts[p,data[p][t]] for p,t in cells])
    return cells,forms,groups

@njit
def masks(a,i,j,trigger_cells,forms,groups):
    vals=(forms[:,0]*a+forms[:,i]+forms[:,j])%83
    offsets=np.full(groups.max()+1,-1)
    for tr in trigger_cells:
        k=groups[tr];off=(-vals[tr])%83
        if offsets[k]>=0 and offsets[k]!=off:return np.zeros((0,83),np.uint8)
        offsets[k]=off
    sets=np.zeros((len(offsets)+1,83),np.uint8)
    for t in range(len(vals)):
        k=groups[t];h=vals[t]
        if offsets[k]>=0:
            h=(h+offsets[k])%83
            if (h==0)!=(t==trigger_cells[0] or t==trigger_cells[1]):return np.zeros((0,83),np.uint8)
            sets[-1,h]=1
        else:sets[k,h]=1
    return sets

def bits(row):
    return int.from_bytes(np.packbits(row,bitorder='little').tobytes(),'little')

def bound(sets,cap,depth=7):
    # Every viable chart translates each component onto the common read set.
    # Ignoring root collisions and allowing free translations only relaxes it.
    unique=sorted(set(bits(row) for row in sets)-{0},key=lambda m:(-m.bit_count(),m))
    lo=unique[0].bit_count()
    if lo>cap:return False
    allbits=(1<<P)-1
    rotations=[list({((m<<s)|(m>>(P-s)))&allbits for s in range(P)}) for m in unique[:depth]]
    nodes=0
    def visit(i,used):
        nonlocal nodes
        nodes+=1
        if nodes>=800:return True  # unresolved
        if i==len(rotations):return True
        for other in rotations[i]:
            joined=used|other
            if joined.bit_count()<=cap and visit(i+1,joined):return True
        return False
    return visit(1,unique[0])

def main():
    source=HERE.parent/'data/corpus.json';prior=HERE/'private_trigger_nine.json'
    prior_grid=HERE/'two_trigger_flank_grid.json'
    data=json.loads(source.read_bytes())['full'];assert sum(map(len,data.values()))==1036
    r=json.loads(prior.read_bytes());grid=json.loads(prior_grid.read_bytes())
    flanks=[tuple(z[:4]) for z in r['unfitted_flanks']]
    links=[(p,t,q,s) for (p,c),t,(q,f),s in edges(data,r['windows'])]
    locs=[tuple(v) for v in grid['locations']]
    cfg=[];disabled=[]
    for item in r['records'][-1]['viable']:
        pools=[[(p,t) for p,ts in block.items() for t in ts] for block in item['choices']]
        for tr in product(*pools):
            no=sum(1<<k for k,(p,t,q,s) in enumerate(flanks) if ((p,t) in tr)!=((q,s) in tr))
            for a in item['ordinary']:
                cfg.append([a,locs.index(tr[0])+1,locs.index(tr[1])+1]);disabled.append(no)
    cfg=np.array(cfg);disabled=np.array(disabled)
    results=[]
    for witness in grid['witnesses']:
        omit=witness['actual'][0]
        used=links+[f for k,f in enumerate(flanks) if k!=omit]
        eq,neq=projection(data,used,locs)
        live=filter_configs(eq,neq,cfg,disabled,((1<<len(flanks))-1)^(1<<omit))
        cells,forms,groups=component_forms(data,used,locs)
        index=np.array([0]+[cells.index(cell) for cell in locs])
        # Each actual chart must give a constant translation per component.
        key=witness['key'];tr=witness['triggers'];ci,cj=[1+locs.index(tuple(v)) for v in tr]
        v=(forms[:,0]*key['ordinary']+forms[:,ci]+forms[:,cj])%P
        actual=np.array([key['decoded'][p][t] for p,t in cells])
        diff=(actual-v)%P
        assert all(len(set(diff[groups==k]))==1 for k in set(groups))
        hist=Counter();passes=[];invalid=0
        for ix in live:
            a,i,j=cfg[ix]
            ss=masks(a,i,j,index[[i,j]],forms,groups)
            if not len(ss):invalid+=1;continue
            # Single component size is a certified bound, no search limit.
            lb=int(ss.sum(axis=1).max());hist[lb]+=1
            if lb<=37 and bound(ss,37):passes.append([int(a),locs[i-1],locs[j-1]])
        rec=dict(omit=omit,linear=len(live),trigger_conflicts=invalid,single_component_histogram=sorted(hist.items()),open_at_37=passes)
        results.append(rec)
        print(omit,len(live),invalid,min(hist),max(hist),len(passes),flush=True)
    out=dict(records=results,scope='All 1036 raw cells; N1683 exactly one omitted flank, exactly two special reads; free private decks, no universal guard. Previously exposed. Component-translation search necessary only.',
             hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,prior,prior_grid,Path(__file__),HERE/'two_trigger_flank_grid.py')})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out))
if __name__=='__main__':main()
