"""Marker phase equations on a single unknown cycle; complete offset enumeration."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import random
from block_marker_columns import solve,main as column_data

HERE=Path(__file__).resolve().parent


def possible(rows,m,picks,wide=False,required_jump=None):
    # Bipartite phase graph: label coordinate = panel phase + t-r + r*jump.
    graph=defaultdict(list)
    for p,pair in picks.items():
        slots=sorted(t for off in pair for t in range(off,len(rows[p])-1,m))
        for r,t in enumerate(slots):
            x=rows[p][t+1]
            graph[83+p].append((x,t-r,r))
            graph[x].append((83+p,r-t,-r))
    chart={}
    groups=[]
    equations=set()
    for origin in graph:
        if origin in chart:continue
        queue=[origin]
        chart[origin]=(0,0)
        for x in queue:
            u,v=chart[x]
            for y,a,b in graph[x]:
                if y not in chart:
                    chart[y]=(u+a,v+b)
                    queue.append(y)
                else:
                    c,d=chart[y]
                    if (u+a,v+b)!=(c,d):
                        equations.add((u+a-c,v+b-d))
        groups.append([chart[x] for x in queue if x<83])
    # For a label known to be on the marker orbit, ordinary emissions at a
    # marker phase would decode as the special input. If the panel phase and
    # label have unrelated origins, defer the constraint to the placement test.
    component={}
    for root in graph:
        if root in component:continue
        queue=[root]
        component[root]=root
        for x in queue:
            for y,_,_ in graph[x]:
                if y not in component:component[y]=root;queue.append(y)
    banned=defaultdict(set)
    for p,pair in picks.items():
        rank=0
        for t,c in enumerate(rows[p][1:]):
            if t%m in pair:
                rank+=1
                continue
            if c in chart:
                a,b=chart[c]
                v,w=chart[83+p]
                banned[component[83+p],component[c]].add((v+t-rank-a,w+rank-b))
    roots=list(dict.fromkeys(component.values()))
    assert len(roots)==len(groups)
    local_bans=set().union(*(banned[r,r] for r in roots))
    # Return the first necessary modular chart. Independent component origins
    # are unconstrained here; this is deliberately a relaxation.
    lengths=range(sum(map(len,groups)),84)
    for length in (reversed(lengths) if wide else lengths):
        for jump in (range(length) if required_jump is None else [required_jump%length]):
            if any((a+b*jump)%length for a,b in equations):continue
            if any((a+b*jump)%length==0 for a,b in local_bans):continue
            if all(len({(a+b*jump)%length for a,b in group})==len(group) for group in groups):
                return length,jump


def main():
    source=HERE.parent/'data/corpus.json'
    prev=HERE/'block_marker_columns.json'
    cfg=json.loads(prev.read_bytes())
    rows=list(json.loads(source.read_bytes())['full'].values())
    control=column_data(True)
    assert sha256(bytes(c for row in control for c in row)).hexdigest()==cfg['control_sha256']
    rng=random.Random(1855)
    keys=[]
    for length,jump in [(83,2),(39,7),(27,0)]:
        m=29
        ring=rng.sample(range(83),length)
        sample=[]
        known={}
        for p,row in enumerate(rows):
            offset=rng.randrange(m)
            pair=sorted([offset,(offset+7)%m])
            known[p]=pair
            phase=rng.randrange(length)
            ct=[row[0]]
            for t in range(len(row)-1):
                special=t%m in pair
                ct.append(ring[phase%length] if special else ring[(phase+rng.randrange(1,length))%length])
                phase+=jump if special else 1
            sample.append(ct)
        assert possible(sample,m,known)
        keys.append(sha256(bytes(ring)).hexdigest())
    result={}
    for tag,data in [('target',rows),('control',control)]:
        cases=[]
        for period,settings in cfg['strong'][tag].items():
            for gap,first in settings.items():
                if first['status']!='pass':continue
                total=0
                live=[]
                def visit(picks):
                    nonlocal total
                    total+=1
                    fit=possible(data,int(period),picks)
                    if fit:live.append(dict(offsets=picks,cycle_jump=fit))
                complete=solve(data,int(period),gap=int(gap),between=True,visit=visit)
                assert complete['status']=='enumerated' and total
                cases.append(dict(period=int(period),gap=int(gap),offset_assignments=total,passed=live))
        result[tag]=cases
    return dict(cases=result,positive_key_hashes=keys,seed=1855,coordinates='raw0, scan bodies [1:end)',
                hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in (source,prev,Path(__file__),HERE/'block_marker_columns.py')})


if __name__=='__main__':
    print(json.dumps(main(),separators=(',',':')))
