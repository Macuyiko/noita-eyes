"""Physical opening with a constant class word and the two fitted fork frames."""
from pathlib import Path
import hashlib
import json
import numpy as np
from ortools.sat.python import cp_model
from crib_seed_unknown_classes import rows_for


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    prior=here/'fork_cycle_transport.json';record=json.loads(prior.read_bytes())['results'][1]
    seed=record['seed'];first=record['constant'][0]
    base=np.array(rows_for(seed)[0]);delta=np.arange(83);delta[:16]=(np.arange(16)+1)%16
    moves=[base,delta[base]];ea,eb=first['directions']
    # Direction + means source used row0, destination used row1.
    left_header=int(ea<0);fork_source=int(eb<0)
    model=cp_model.CpModel()
    pos=[model.new_int_var(0,82,f'pos{c}') for c in range(83)]
    model.add_all_different(pos)
    tag=[model.new_int_var(0,2,f'head{i}') for i in range(83)]
    read=[model.new_bool_var(f'read{i}') for i in range(83)]
    for i in range(83):
        model.add(tag[i]>0).only_enforce_if(read[i])
        model.add(tag[i]==0).only_enforce_if(read[i].Not())
        for z,move in enumerate(moves):
            landing=int(np.argsort(move)[i]);flag=model.new_bool_var('')
            model.add(tag[i]==z+1).only_enforce_if(flag)
            model.add(tag[i]!=z+1).only_enforce_if(flag.Not())
            model.add(read[landing]==0).only_enforce_if(flag)
    model.add(sum(read)==37)
    identity=np.arange(83);u=identity.copy()
    for _ in range(21):u=u[base]
    constraints=[]
    def frame(pair,start,end,errors,perm):
        for t in range(start,end):
            x=rows[pair[0]][t];y=rows[pair[1]][t]
            if t not in errors:model.add_element(pos[x],perm.tolist(),pos[y])
            else:
                nxt=model.new_int_var(0,82,'');model.add_element(pos[x],perm.tolist(),nxt);model.add(nxt!=pos[y])
    frame(('E1','W1'),1,50,(25,27),delta if ea==1 else np.argsort(delta))
    frame(('E4','E5'),22,43,(23,),u[(delta if eb==1 else np.argsort(delta))[np.argsort(u)]])
    physical=[]
    for name,bits in [('E1',[left_header]),('W1',[1-left_header]),('E4',[0]*21+[fork_source]),('E5',[0]*21+[1-fork_source])]:
        state=identity.copy()
        for t,b in enumerate(bits):
            c=rows[name][t]
            head=model.new_int_var(0,82,'')
            model.add_element(pos[c],np.argsort(state).tolist(),head)
            model.add_element(head,tag,b+1)
            state=state[moves[b]]
        physical.append((name,bits))
    for label,slot in enumerate(np.argsort(first['root'])):model.add_hint(pos[label],int(slot))
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=8;solver.parameters.random_seed=1636
    solver.parameters.max_time_in_seconds=60
    status=solver.status_name(solver.solve(model));print(status,solver.wall_time,solver.num_branches,flush=True)
    out=dict(seed=seed,status=status,branches=solver.num_branches,seconds=solver.wall_time,directions=[ea,eb],K=37)
    if status in ('FEASIBLE','OPTIMAL'):
        root=np.argsort([solver.value(x) for x in pos]);tags=[solver.value(x) for x in tag]
        assert sum(x>0 for x in tags)==37
        for i,k in enumerate(tags):
            if k:assert tags[np.argsort(moves[k-1])[i]]==0
        decoded={}
        for name,bits in physical:
            deck=root.copy();heads=[]
            for t,b in enumerate(bits):
                h=int(np.argsort(deck)[rows[name][t]]);assert tags[h]==b+1
                heads.append(h);deck=deck[moves[b]]
            decoded[name]=heads
        # Deterministic extension from this complete fitted key, raw panels already exposed.
        stops={}
        for name,cells in rows.items():
            deck=root.copy()
            for t,c in enumerate(cells):
                h=int(np.argsort(deck)[c]);k=tags[h]
                if not k:break
                deck=deck[moves[k-1]]
            else:t=len(cells)
            stops[name]=t
        out.update(root=root.tolist(),tags=tags,decoded=decoded,first_unreadable=stops)
        print(stops)
    files=[Path(__file__),prior,corpus,here/'crib_seed_unknown_classes.py']
    out['hashes']={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files}
    out['coordinates']='E4/E5 raw0:22 and E1/W1 raw0 only physical; other frame reads relational'
    here.joinpath('fork_constant_physical.json').write_text(json.dumps(out))

if __name__=='__main__':main()
