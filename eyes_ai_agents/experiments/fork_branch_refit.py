"""Refit label locations under fixed physical class schedules, including branch reads."""
from pathlib import Path
import hashlib
import json
import numpy as np
from ortools.sat.python import cp_model
from crib_seed_unknown_classes import rows_for
from fork_nine_headers import replay


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    prior=here/'fork_dynamic_headers.json';key=json.loads(prior.read_bytes())['opening'][0]
    recipe=here/'fork_constant_physical.json';seed=json.loads(recipe.read_bytes())['seed']
    base=np.array(rows_for(seed)[0]);delta=np.arange(83);delta[:16]=(np.arange(16)+1)%16
    moves=[base,delta[base]];inv=[np.argsort(r) for r in moves]
    trained={'E1':50,'W1':50,'E4':43,'E5':43}
    auxiliary=[a for a in rows if a not in trained]
    initial=replay(key['root'],key['tags'],moves,rows)
    model=cp_model.CpModel()
    def slot():return model.new_int_var(0,82,'')
    positions=[slot() for _ in range(83)];model.add_all_different(positions)
    tags=[model.new_int_var(0,2,'') for _ in positions]
    flags=[[model.new_bool_var('') for _ in positions] for k in range(2)]
    for h in range(83):
        model.add(tags[h]==flags[0][h]+2*flags[1][h])
        for k in range(2):model.add(tags[inv[k][h]]==0).only_enforce_if(flags[k][h])
    model.add(sum(flags[0])+sum(flags[1])==37)
    heads={};gates={};forbid={}
    for a,row in rows.items():
        state=np.arange(83);heads[a]=[];end=trained.get(a,key['stops'][a])
        for t in range(end+int(a not in trained)):
            h=slot();model.add_element(positions[row[t]],np.argsort(state).tolist(),h);heads[a].append(h)
            if t==end:
                g=model.new_bool_var('');v=model.new_int_var(0,2,'')
                model.add_element(h,tags,v);model.add(v>0).only_enforce_if(g)
                f=model.new_bool_var('');model.add(v==0).only_enforce_if(f)
                gates[a]=g;forbid[a]=f
            else:
                k=key['tags'][initial[a][t]]
                model.add_element(h,tags,k);state=state[moves[k-1]]
    for a,b,n,bad in [('E1','W1',50,{25,27}),('E4','E5',43,{21,23})]:
        for t in range(1,n):model.add(heads[a][t]!=heads[b][t] if t in bad else heads[a][t]==heads[b][t])
    for c,h in enumerate(np.argsort(key['root'])):model.add_hint(positions[c],int(h))
    for h,k in enumerate(key['tags']):model.add_hint(tags[h],k)
    s=cp_model.CpSolver();s.parameters.num_search_workers=8;s.parameters.random_seed=1639
    s.parameters.max_time_in_seconds=45
    cases=[]
    def test(names,unreadable=None):
        model.clear_assumptions();model.add_assumptions([g if a in names else g.Not() for a,g in gates.items()])
        if unreadable is not None:model.add_assumption(forbid[unreadable])
        status=s.status_name(s.solve(model))
        out=dict(names=names,unreadable=unreadable,status=status,branches=s.num_branches,seconds=s.wall_time)
        if status in ('FEASIBLE','OPTIMAL'):
            root=np.argsort([s.value(x) for x in positions]).tolist();tg=[s.value(x) for x in tags]
            assert sum(k>0 for k in tg)==37 and all(not k or tg[inv[k-1][h]]==0 for h,k in enumerate(tg))
            pt=replay(root,tg,moves,rows)
            for a,x in rows.items():
                n=trained.get(a,key['stops'][a])
                assert [tg[h] for h in pt[a][:n]]==[key['tags'][h] for h in initial[a][:n]]
            if unreadable is not None:assert len(pt[unreadable])==key['stops'][unreadable]
            assert all(len(pt[a])>key['stops'][a] for a in names)
            assert all([t for t in range(1,n) if pt[a][t]!=pt[b][t]]==bad for a,b,n,bad in [('E1','W1',50,[25,27]),('E4','E5',43,[21,23])])
            out.update(root=root,tags=tg,stops={a:len(x) for a,x in pt.items()},key_sha256=hashlib.sha256(bytes(root+tg)).hexdigest())
        print(names,status,round(s.wall_time,2),out.get('stops'),flush=True);cases.append(out)
        return status
    assert test([]) in ('FEASIBLE','OPTIMAL')
    if test(auxiliary) not in ('FEASIBLE','OPTIMAL'):
        for a in auxiliary:test([a])
    else:
        for a in auxiliary:test([b for b in auxiliary if b!=a],a)
    files=[Path(__file__),corpus,prior,recipe,here/'fork_nine_headers.py',here/'crib_seed_unknown_classes.py']
    here.joinpath('fork_branch_refit.json').write_text(json.dumps(dict(cases=cases,coordinates='N1638 strong fit; raw first previously divergent CT per auxiliary panel; full previously exposed',
        hashes={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in files})))
if __name__=='__main__':main()

