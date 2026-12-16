"""Reoptimize the packet lengths under the weak policies, checking whole-component placements."""
from collections import defaultdict
from hashlib import sha256
import gzip
import json
from pathlib import Path
import numpy as np
from ortools.sat.python import cp_model
from clock_rotating_packets import source,here,lengths,evaluate
from clock_packet_joint import fit


def supports(rows,edges):
    names=list(rows)
    graph=defaultdict(list)
    sites=defaultdict(list)
    for i,r in enumerate(rows.values()):
        for t,c in enumerate(r[1:]):sites[i,c].append(t)
    for n,i,m,j in edges:
        a=(names.index(n),rows[n][i]);b=(names.index(m),rows[m][j])
        graph[a].append((b,i-j));graph[b].append((a,j-i))
    out=[[np.zeros((83,L),dtype=bool) for L in lengths] for n in names]
    unseen={(p,c) for p in range(len(rows)) for c in range(83)}
    while unseen:
        start=min(unseen)
        ds={start:0};stack=[start];defects=[]
        while stack:
            a=stack.pop()
            for b,d in graph[a]:
                if b not in ds:ds[b]=ds[a]+d;stack.append(b)
                else:defects.append(ds[a]+d-ds[b])
        unseen.difference_update(ds)
        for q,L in enumerate(lengths):
            if any(d%L for d in defects) or len({(p,d%L) for (p,c),d in ds.items()})!=len(ds):continue
            phase=np.arange(L)
            valid=np.ones(L,bool)
            for a,d in ds.items():
                for t in sites[a]:
                    h=(phase+t+d)%L
                    valid &= (h%2==0)&(h<2*(L//2))
            for (p,c),d in ds.items():
                out[p][q][c]=np.roll(valid,d%L)
    return out


def family(rows,edges,log):
    mats=supports(rows,edges)
    model=cp_model.CpModel()
    ks=[model.new_int_var(0,83//int(m),'') for m in lengths]
    model.add(sum(int(m)*v for m,v in zip(lengths,ks))==83)
    model.minimize(sum((84*int(m%2)+1)*v for m,v in zip(lengths,ks)))
    cuts=set()
    def add(co,rhs):
        if (co,rhs) not in cuts:
            model.add(sum(c*v for c,v in zip(co,ks))>=rhs)
            cuts.add((co,rhs))
    for panel in mats:
        for c in range(83):add(tuple(int(m[c].sum()) for m in panel),1)
    physical=0
    for it in range(200):
        sat=cp_model.CpSolver()
        sat.parameters.num_search_workers=16
        sat.parameters.max_time_in_seconds=10
        sat.parameters.log_search_progress=True
        sat.parameters.log_to_stdout=False
        lines=[];sat.log_callback=lines.append
        status=sat.solve(model);log.write('\n'.join(lines))
        if status==cp_model.INFEASIBLE:
            return dict(status='excluded',iterations=it,physical=physical,cuts=len(cuts))
        if status!=cp_model.OPTIMAL:break
        counts=[sat.value(k) for k in ks]
        passed=True
        for panel in mats:
            _,cut=evaluate(panel,counts)
            if cut:add(*cut);passed=False
        if passed:
            cycles=[int(m) for m,count in zip(lengths,counts) for _ in range(count)]
            physical+=1
            res,lines=fit(rows,cycles,edges);log.write(lines)
            if 'decks' in res:
                return dict(status='fit',iterations=it+1,physical=physical,cycles=cycles,fit=res)
            if res['status'] not in ('INFEASIBLE','empty component'):
                return dict(status='capped physical',cycles=cycles)
            model.add_forbidden_assignments(ks,[counts])
    return dict(status='capped',physical=physical,cuts=len(cuts))


if __name__=='__main__':
    rows=json.loads(source.read_bytes())['full']
    base=here/'clock_packet_joint.json'
    old=json.loads(base.read_bytes())['results']
    results={}
    with gzip.open(Path(__file__).with_suffix('.log.gz'),'wt',encoding='utf8') as f:
        for label in ('weak','openings','both'):
            r=family(rows,old[label]['edges'],f)
            print(label,r['status'],r.get('cycles'),r.get('iterations'),flush=True)
            results[label]=r
    paths=(source,base,Path(__file__),here/'clock_rotating_packets.py',here/'clock_packet_joint.py')
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,
        coordinates='All raw[1,end), same hypotheses as N1982. All maximum-occupancy masks per cycle, arbitrary private layouts; fully retrospective.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
