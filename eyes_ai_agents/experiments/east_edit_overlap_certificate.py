import itertools,json
from hashlib import sha256
from pathlib import Path
from east_edit_joint_two_swaps import anchors,candidates,transform,bijection
from ortools.sat.python import cp_model

if __name__=='__main__':
    here=Path(__file__).parent
    files=[here.parent/'data/corpus.json',here/'east_edit_support_transport.json',here/'east_edit_joint_two_swaps.py',Path(__file__)]
    panels=json.loads(files[0].read_bytes())['full']
    a=panels['E4'][57:102];b=panels['E5'][58:103];w=panels['W4'][59:67]+panels['W4'][68:105];i,j=10,41
    ra=candidates([anchors(a,w,i,8,45),anchors(a,b,i,0,j)])[1]
    rb=candidates([anchors(b,w,j,8,45),anchors(b,a,j,i+1,45)])[1]
    clauses=set();n=0;attempts=0;conjugates=set()
    keep=[t for t in range(45) if t not in (i,j)]
    for pa,pb in itertools.product(ra,rb):
        aa=transform(a,i,pa);bb=transform(b,j,pb)
        frame=bijection((bb[t],aa[t]) for t in keep)
        if frame is None:continue
        transported=tuple(sorted((frame[c],frame[h]) for c,h in pb.items()))
        assert set(pa).isdisjoint(x for x,y in transported)
        conjugates.add(transported)
        n+=1
        for v,u in itertools.product(pb,pa):
            reject=tuple(t for t in keep if (bb[t]==v)!=(aa[t]==u))
            assert reject
            clauses.add(reject);attempts+=1
    assert n==2352
    model=cp_model.CpModel()
    take={t:model.new_bool_var(str(t)) for t in keep}
    for c in sorted(clauses):model.add_bool_or([take[t] for t in c])
    model.minimize(sum(take.values()))
    solver=cp_model.CpSolver();solver.parameters.num_search_workers=8
    status=solver.solve(model)
    assert status==cp_model.OPTIMAL
    cert=[t for t in keep if solver.value(take[t])]
    assert all(set(cert).intersection(c) for c in clauses)
    assert conjugates=={((23,56),(26,65),(56,23),(65,26))}
    out=dict(transported_e5_change=list(conjugates),e4_positions=[57+t for t in cert],e5_positions=[58+t for t in cert],pair_count=n,shared_card_hypotheses=attempts,distinct_clauses=len(clauses),optimal_bound=solver.best_objective_bound,solver_stats=solver.response_stats(),
             coords='Zero-based raw. Given independently enumerated surviving change pairs, each possible common moved card conflicts with at least one of the selected aligned East reads under bijection. West used to restrict change pairs. Certificate uses only nonedit columns. All windows exposed.',
             hashes={str(p.relative_to(here.parent)):sha256(p.read_bytes()).hexdigest() for p in files})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
    print(n,attempts,len(clauses),out['e4_positions'])
