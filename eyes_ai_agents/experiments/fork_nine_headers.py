"""Refit layout with frozen four-panel class tapes and all nine raw headers."""
import hashlib
import json
from pathlib import Path
import numpy as np
from ortools.sat.python import cp_model
from crib_seed_unknown_classes import rows_for


def replay(root,tags,moves,rows):
    decoded={}
    for name,row in rows.items():
        deck=list(root);pt=[]
        for c in row:
            h=deck.index(c);k=tags[h]
            if not k:break
            assert deck[h]==c
            pt.append(h);deck=[deck[x] for x in moves[k-1]]
        decoded[name]=pt
    return decoded


def main():
    here=Path(__file__).resolve().parent
    corpus=here.parent/'data/corpus.json';rows=json.loads(corpus.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    prior=here/'fork_dynamic_physical.json';key=json.loads(prior.read_bytes())['joint'][-1]
    recipe=here/'fork_constant_physical.json';f=json.loads(recipe.read_bytes())
    base=np.array(rows_for(f['seed'])[0])
    delta=np.arange(83);delta[:16]=(np.arange(16)+1)%16
    moves=[base,delta[base]];inv=[np.argsort(r) for r in moves]
    before=replay(key['root'],key['tags'],moves,rows)
    assert {a:len(x) for a,x in before.items()}==key['stops']
    lengths={'E1':50,'W1':50,'E4':43,'E5':43}
    bits={a:[key['tags'][h]-1 for h in before[a][:end]] for a,end in lengths.items()}
    for a,b,n,bad in [('E1','W1',50,[25,27]),('E4','E5',43,[21,23])]:
        assert [i for i in range(1,n) if before[a][i]!=before[b][i]]==bad
    used={h for a,end in lengths.items() for h in before[a][:end]}
    blockers={}
    for name in rows:
        h=key['root'].index(rows[name][0])
        blockers[name]=dict(slot=h,incoming=[i for i in sorted(used) if inv[key['tags'][i]-1][i]==h],
            landings_used=[bool(v[h] in used) for v in inv])
    model=cp_model.CpModel()
    pos=[model.new_int_var(0,82,f'pos{c}') for c in range(83)]
    model.add_all_different(pos)
    tag=[model.new_int_var(0,2,'') for _ in pos]
    flags=[[model.new_bool_var('') for _ in pos] for k in range(2)]
    for i in range(83):
        model.add(tag[i]==flags[0][i]+2*flags[1][i])
        for k in range(2):model.add(tag[int(inv[k][i])]==0).only_enforce_if(flags[k][i])
    model.add(sum(flags[0])+sum(flags[1])==37)
    heads={}
    for name,tape in bits.items():
        state=np.arange(83);heads[name]=[]
        for t,k in enumerate(tape):
            h=model.new_int_var(0,82,'')
            model.add_element(pos[rows[name][t]],np.argsort(state).tolist(),h)
            model.add_element(h,tag,k+1)
            heads[name].append(h)
            state=state[moves[k]]
    for a,b,n,err in [('E1','W1',50,(25,27)),('E4','E5',43,(21,23))]:
        for t in range(1,n):
            x,y=heads[a][t],heads[b][t]
            model.add(x!=y if t in err else x==y)
    optional=sorted(rows.keys()-lengths.keys());require=[]
    for name in optional:
        z=model.new_int_var(0,2,'');model.add_element(pos[rows[name][0]],tag,z)
        must=model.new_bool_var('');model.add(z>=1).only_enforce_if(must);require.append(must)
    model.add_assumptions(require)
    for c,h in enumerate(np.argsort(key['root'])):model.add_hint(pos[c],int(h))
    for i,k in enumerate(key['tags']):model.add_hint(tag[i],k)
    s=cp_model.CpSolver();s.parameters.num_search_workers=8;s.parameters.max_time_in_seconds=90
    status=s.status_name(s.solve(model))
    out=dict(status=status,seconds=s.wall_time,branches=s.num_branches,blockers=blockers,prior_used_heads=sorted(used))
    if status in ('FEASIBLE','OPTIMAL'):
        root=np.argsort([s.value(x) for x in pos]).tolist();tags=[s.value(x) for x in tag]
        assert sum(k>0 for k in tags)==37
        assert all(not k or tags[inv[k-1][i]]==0 for i,k in enumerate(tags))
        pt=replay(root,tags,moves,rows)
        assert all(pt.values()) and all([tags[h]-1 for h in pt[a][:len(tape)]]==tape for a,tape in bits.items())
        for a,b,n,err in [('E1','W1',50,[25,27]),('E4','E5',43,[21,23])]:
            assert [i for i in range(1,n) if pt[a][i]!=pt[b][i]]==err
        out.update(root=root,tags=tags,stops={a:len(x) for a,x in pt.items()},key_sha256=hashlib.sha256(bytes(root+tags)).hexdigest())
    subsets=[]
    for mask in range(1<<len(optional)):
        wanted=[optional[i] for i in range(len(optional)) if mask>>i&1]
        model.clear_assumptions()
        model.add_assumptions([v if mask>>i&1 else v.Not() for i,v in enumerate(require)])
        st=s.status_name(s.solve(model))
        rec=dict(wanted=wanted,status=st)
        if st in ('OPTIMAL','FEASIBLE'):
            root=np.argsort([s.value(x) for x in pos]).tolist();tags=[s.value(x) for x in tag]
            replayed=replay(root,tags,moves,rows)
            assert all(replayed[a] for a in wanted)
            assert all([tags[h]-1 for h in replayed[a][:len(tape)]]==tape for a,tape in bits.items())
            rec.update(root=root,tags=tags,stops={a:len(x) for a,x in replayed.items()})
        subsets.append(rec)
    out['subsets']=subsets
    minimal=[v['wanted'] for v in subsets if v['status']=='INFEASIBLE' and not any(u['status']=='INFEASIBLE' and set(u['wanted'])<set(v['wanted']) for u in subsets)]
    print(status,'minimal rejected header sets',minimal,flush=True)
    files=[Path(__file__),prior,recipe,corpus,here/'crib_seed_unknown_classes.py']
    out.update(hashes={x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in files},coordinates='frozen E1/W1 raw[0:50),E4/E5 raw[0:43); five other raw0 header reads only; previously exposed')
    here.joinpath('fork_nine_headers.json').write_text(json.dumps(out))

if __name__=='__main__':main()

