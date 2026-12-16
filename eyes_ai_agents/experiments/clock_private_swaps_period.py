"""Short return obstructions and certified periodic read palettes with private swaps."""
from hashlib import sha256
import gzip
import json
from pathlib import Path
import numpy as np
from ortools.sat.python import cp_model
from clock_private_swaps import cover,root,trial


def graph(rows,period):
    states=[set() for _ in range(period)]
    for a,row in enumerate(rows):
        for t,c in enumerate(row):states[t%period].add(83*a+c)
    edges=set()
    for i,here in enumerate(states):
        for a in here:
            for b in states[(i+1)%period]:
                if a==b:return None
                if a//83!=b//83:edges.add(tuple(sorted((a,b))))
    return sorted(edges)


def palettes(required,k):
    if k==26:
        chosen=[set(v) for v in required]
        for i,v in enumerate(chosen):
            neighbors=chosen[i-1]|chosen[(i+1)%len(chosen)]
            extra=sorted(set(range(83))-v-neighbors)
            v.update(extra[:k-len(v)])
        return chosen
    model=cp_model.CpModel()
    bits=[[model.new_bool_var('') for _ in range(83)] for v in required]
    for i,v in enumerate(required):
        model.add(sum(bits[i])==k)
        for c in v:model.add(bits[i][c]==1)
        for c in range(83):model.add(bits[i][c]+bits[i-1][c]<=1)
    solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=16
    solver.parameters.max_time_in_seconds=20
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    log=[]
    solver.log_callback=log.append
    status=solver.solve(model)
    with gzip.open(Path(__file__).with_suffix('.palettes.log.gz'),'at',encoding='utf8') as f:f.write('\n'.join(log))
    if status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):return None
    return [{c for c,x in enumerate(row) if solver.value(x)} for row in bits]


if __name__=='__main__':
    src=root/'data/corpus.json'
    full=json.loads(src.read_bytes())['full']
    rows=[r[1:] for r in full.values()]
    gaps={j-i:(n,i+1,j+1,r[i]) for n,r in zip(full,rows)
          for j in range(len(r)) for i in range(j) if r[i]==r[j]}
    rejected={}
    possible=[]
    for p in range(1,138):
        bad=next((v for g,v in gaps.items() if (g-1)%p==0 or (g+1)%p==0),None)
        if bad:rejected[p]=bad
        else:possible.append(p)
    results={}
    minperiod=None
    min_four=None
    with gzip.open(Path(__file__).with_suffix('.log.gz'),'wt',encoding='utf8') as f:
        for p in possible:
            edges=graph(rows,p)
            assert edges is not None
            lower,log=cover(edges,len(rows))
            f.write(log)
            result=dict(cover_lower=lower)
            results[p]=result
            if minperiod is not None and lower>8:continue
            adj=[[] for _ in range(9*83)]
            for a,b in edges:adj[a].append(b);adj[b].append(a)
            degrees=np.array(list(map(len,adj)))
            neighbors=np.zeros((len(adj),degrees.max()),np.int64)
            for i,v in enumerate(adj):neighbors[i,:len(v)]=v
            for cap in range((lower+1)//2, (lower+1)//2+4 if minperiod is None else 5):
                for seed in range(12):
                    cost,colors=trial(neighbors,degrees,9,cap,1978000+seed,200000)
                    if cost:continue
                    assert all(colors[a]!=colors[b] for a,b in edges)
                    perms=colors.reshape((9,83))
                    assert all(all(v[v[c]]==c for c in range(83)) and sum(v!=np.arange(83))<=2*cap for v in perms)
                    required=[set() for _ in range(p)]
                    for a,row in enumerate(rows):
                        for t,c in enumerate(row):required[t%p].add(int(perms[a,c]))
                    fits={}
                    for k in (26,37):
                        read=palettes(required,k)
                        if read is None:continue
                        assert all(len(v)==k and required[i]<=v and not v&read[i-1] for i,v in enumerate(read))
                        fits[k]=[sorted(v) for v in read]
                    assert 26 in fits
                    result.update(cap=cap,permutations=perms.tolist(),palettes=fits,
                                  key_hash=sha256(json.dumps([perms.tolist(),fits],sort_keys=True).encode()).hexdigest())
                    if minperiod is None:minperiod=p
                    if cap<=4:min_four=p
                    break
                if 'cap' in result:break
            print(p,lower,result.get('cap'),list(result.get('palettes',{})),flush=True)
            if min_four is not None:break
    paths=(src,Path(__file__),Path(__file__).with_name('clock_private_swaps.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=results,rejected=rejected,
        first_witness=minperiod,first_four_witness=min_four,possible_from_lags=possible,
        coordinates='All raw[1,end), common phase starts; equal-label obstruction endpoint coordinates raw inclusive. Private initial label permutations around one arbitrary periodic read schedule; no PT ties. Entire target fitted.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
