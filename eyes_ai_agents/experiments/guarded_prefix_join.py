"""Couple the actual class choices across tracked cards in each panel prefix."""
from pathlib import Path
import hashlib
import json
import numpy as np
from ortools.sat.python import cp_model
from guarded_card_hall import allowed,tables
from crib_seed_unknown_classes import rows_for


def fit(rows,base,tag,hint,depth,budget):
    n=len(base);delta=np.arange(n);delta[:16]=(np.arange(16)+1)%16
    moves=np.array([base,delta[base]]);inv=np.array([np.argsort(r) for r in moves])
    ctx=tables(rows,inv);model=cp_model.CpModel()
    root=[]
    for c in range(n):
        choices=np.flatnonzero(allowed(c,tag,*ctx,inv)).tolist()
        root.append(model.new_int_var_from_domain(cp_model.Domain.from_values(choices),''))
        model.add_hint(root[-1],hint[c])
    model.add_all_different(root)
    for row in rows:
        bits=[model.new_bool_var('') for _ in range(depth)]
        cache={}
        for t,c in enumerate(row[:depth]):
            h,start=cache.get(c,(root[c],0))
            for s in range(start,t):
                nxt=model.new_int_var(0,n-1,'')
                for k in (0,1):model.add_element(h,inv[k].tolist(),nxt).only_enforce_if(bits[s] if k else bits[s].Not())
                h=nxt
            model.add_element(h,tag.tolist(),bits[t]+1)
            cache[c]=(h,t)
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=8
    solver.parameters.max_time_in_seconds=budget;solver.parameters.random_seed=1643
    status=solver.status_name(solver.solve(model))
    out=dict(depth=depth,status=status,branches=solver.num_branches,seconds=solver.wall_time)
    if status in ('FEASIBLE','OPTIMAL'):
        slots=[solver.value(x) for x in root];deck0=np.argsort(slots)
        stops=[]
        for row in rows:
            deck=deck0.copy()
            for t,c in enumerate(row):
                h=int(np.flatnonzero(deck==c)[0]);k=tag[h]
                if not k:break
                deck=deck[moves[k-1]]
            else:t=len(row)
            assert t>=depth;stops.append(t)
        out.update(slots=slots,stops=stops)
    return out


def main():
    here=Path(__file__).resolve().parent;source=here.parent/'data/corpus.json'
    rows=list(json.loads(source.read_bytes())['full'].values());assert sum(map(len,rows))==1036
    prior=here/'guarded_card_hall.json';data=json.loads(prior.read_bytes())
    # Plant on the actual first layout; solver sees all true-position hints.
    rng=np.random.default_rng(1643)
    results={}
    for i,(seed,rec) in enumerate(data['results'].items()):
        seed=int(seed);base=np.array(rows_for(seed)[0]);tag=np.array(rec['fit']['tags'])
        if i==0:
            plant=[];delta=np.arange(83);delta[:16]=(np.arange(16)+1)%16;moves=[base,delta[base]]
            root=rng.permutation(83)
            for row in rows:
                deck=root.copy();ct=[]
                for h in rng.choice(np.flatnonzero(tag),size=len(row)):
                    ct.append(int(deck[h]));deck=deck[moves[tag[h]-1]]
                plant.append(ct)
            control=fit(plant,base,tag,np.argsort(root),6,30)
            assert 'slots' in control
        cases=[];hint=rec['fit']['slots']
        for d in (6,12):
            z=fit(rows,base,tag,hint,d,25);cases.append(z)
            if 'slots' in z:hint=z['slots']
            print(seed,d,z['status'],round(z['seconds'],2),z['branches'],flush=True)
            if z['status']=='INFEASIBLE':break
        results[seed]=cases
    files=[Path(__file__),source,prior,here/'guarded_card_hall.py',here/'crib_seed_unknown_classes.py']
    here.joinpath('guarded_prefix_join.json').write_text(json.dumps(dict(results=results,control=control,plant_key_sha256=hashlib.sha256(bytes(root.tolist())).hexdigest(),coordinates='all nine raw[0:d) physical; full later panel data used for per-card root domains',
        hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})))
if __name__=='__main__':main()
