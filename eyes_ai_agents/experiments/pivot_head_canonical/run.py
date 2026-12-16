import hashlib
import importlib.util
import itertools
import json
import random
import time
from pathlib import Path
from ortools.sat.python import cp_model
import symmetry as Q

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
SOURCE=ROOT/'experiments/pivot_unknown_chart/source.json'
ORBIT=ROOT/'experiments/pivot_head_gauge/result.json'
ENCODER=ROOT/'experiments/pivot_unknown_chart/run.py'
TRAIN=[0,1,2,6,7,8];RESERVE=[3,4,5]


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def decode(rows,key):
    pairs=list(itertools.combinations(range(13),2));heads=list(itertools.combinations(range(1,13),2));out=[]
    for row in rows:
        cards=list(range(13));ops=[]
        for eye in row:
            value=key[eye]
            if value>=78:
                ops.append(66+value-78)
            else:
                a,b=pairs[value];i,j=sorted((cards.index(a),cards.index(b)));assert i>0
                ops.append(heads.index((i,j)));cards[0],cards[i],cards[j]=cards[i],cards[j],cards[0]
        out.append(ops)
    return out


def preference_checks():
    checks=0
    for m in range(2,6):
        edges=list(itertools.combinations(range(m),2))
        for mask in range(1<<len(edges)):
            selected={e for k,e in enumerate(edges) if mask&(1<<k)};pred=[set() for _ in range(m)]
            for a,b in selected:
                pred[b].add(a)
            for preference in itertools.permutations(range(m)):
                rank={v:i for i,v in enumerate(preference)};order=[]
                while len(order)<m:
                    available=[v for v in range(m) if v not in order and pred[v]<=set(order)]
                    order.append(min(available,key=rank.get))
                assert all(tuple(sorted((a,b))) in selected or rank[a]<rank[b] for a,b in zip(order,order[1:]))
                checks+=1
    return checks


def kernel(chart,palette,n,u):
    total=len(chart);h=(n-1)*(n-2)//2;m=cp_model.CpModel()
    variables=[m.new_int_var(0,total-1,f'chart{i}') for i in range(total)];m.add_all_different(variables)
    used=[m.new_bool_var(f'used{k}') for k in range(h+u)]
    for v,c in zip(variables,chart):
        m.add(v==c)
    for k,v in enumerate(used):
        m.add(v==int(k in palette))
    extracted=Q.find_used(m,h+u);assert [v.index for v in extracted]==[v.index for v in used]
    Q.add_cuts(m,variables,extracted,n,u);assert not m.validate()
    solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.random_seed=653
    solver.parameters.max_time_in_seconds=3;status=solver.solve(m)
    expected=Q.allowed(chart,palette,n,u)
    assert status not in (cp_model.UNKNOWN,cp_model.MODEL_INVALID)
    assert (status in (cp_model.OPTIMAL,cp_model.FEASIBLE))==expected
    return dict(n=n,u=u,chart=chart,palette=palette,expected=expected,status=solver.status_name(status))


def main():
    started=time.monotonic();src=json.loads(SOURCE.read_bytes());orbit=json.loads(ORBIT.read_bytes())
    preference_cases=preference_checks();print('preference cases',preference_cases,flush=True)
    survivors=[];normalizations=[];checks=[];alignments=[]
    for r in orbit['records']:
        palette=sorted(r['code_map'][c] for c in src['palette'])
        if Q.allowed(r['chart'],palette,13,5):
            survivors.append(r['chart_sha256'])
        normal=Q.normalize(r['chart'],palette,13,5)
        assert Q.allowed(normal['chart'],normal['palette'],13,5)
        expected_map=[normal['code_map'][c] for c in r['code_map']]
        decoded=decode(src['rows'],normal['chart'])
        assert decoded==[[expected_map[c] for c in row] for row in src['canonical_inputs']]
        assert digest(normal['chart']) in {x['chart_sha256'] for x in orbit['records']}
        normalizations.append(dict(initial=r['chart_sha256'],final=digest(normal['chart']),swaps=len(normal['steps'])))
        checks.append(kernel(r['chart'],palette,13,5))
        train=Q.training_alignment([decoded[p] for p in TRAIN],[src['canonical_inputs'][p] for p in TRAIN])
        assert train is not None
        frozen=digest(train)
        assert Q.apply_alignment([decoded[p] for p in RESERVE],train)==[src['canonical_inputs'][p] for p in RESERVE]
        alignments.append(frozen)
    rng=random.Random(653000)
    for n in (3,4):
        u=2;p=n*(n-1)//2;h=(n-1)*(n-2)//2
        for _ in range(20):
            chart=rng.sample(range(p+u),p+u);auxeyes=[i for i,v in enumerate(chart) if v>=p]
            for k,eye in enumerate(auxeyes):
                chart[eye]=p+k
            palette=[k for k in range(h) if rng.randrange(2)]+list(range(h,h+u))
            checks.append(kernel(chart,palette,n,u))
    old=json.loads((ROOT/'experiments/pivot_affine_chart/ambiguity.json').read_bytes())
    assert Q.training_alignment(old['first_witness_train_codes'],old['original_train_codes']) is None
    spec=importlib.util.spec_from_file_location('existing_encoder',ENCODER)
    P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
    model,chart=P.build([src['rows'][p] for p in TRAIN],13,5,37)
    before=(len(model.proto.variables),len(model.proto.constraints));used=Q.find_used(model,71)
    Q.add_cuts(model,chart,used,13,5);assert not model.validate()
    after=(len(model.proto.variables),len(model.proto.constraints))
    assert len(checks)==256 and time.monotonic()-started<60
    files=[SOURCE,ORBIT,ENCODER,HERE/'PLAN.md',HERE/'symmetry.py',Path(__file__),ROOT/'experiments/pivot_affine_chart/ambiguity.json']
    d=dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
           preference_cases=preference_cases,source_orbit_size=216,local_cut_survivors=survivors,
           normalizations=normalizations,native_kernel_checks=checks,training_alignment_hashes=alignments,
           nonbijective_old_witness_rejected=True,base_model=before,reduced_model=after,
           seconds=time.monotonic()-started,actual_fits=0,large_recovery_solves=0)
    (HERE/'result.json').write_text(json.dumps(d,separators=(',',':'))+'\n',encoding='utf-8')
    print('source survivors',len(survivors),'kernel checks',len(checks),'model',before,'to',after,'seconds',d['seconds'],flush=True)


if __name__=='__main__':
    main()
