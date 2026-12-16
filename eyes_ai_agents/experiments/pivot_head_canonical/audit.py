import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
DECODER=ROOT/'experiments/pivot_unknown_chart/audit.py'
spec=importlib.util.spec_from_file_location('independent_card_positions',DECODER)
A=importlib.util.module_from_spec(spec);spec.loader.exec_module(A)
PAIRS=list(itertools.combinations(range(13),2));HEADS=list(itertools.combinations(range(1,13),2))
TRAIN=[0,1,2,6,7,8];RESERVE=[3,4,5]


def signature(chart,n):
    pairs=list(itertools.combinations(range(n),2));inverse={value:eye for eye,value in enumerate(chart)}
    return [tuple(sorted(inverse[k] for k,pair in enumerate(pairs) if v in pair)[:2]) for v in range(n)]


def passes(chart,palette,n):
    heads=list(itertools.combinations(range(1,n),2));rank=signature(chart,n)
    return all(heads.index((i,i+1)) in palette or rank[i]<rank[i+1] for i in range(1,n-1))


def preference_check():
    total=0
    for m in range(2,6):
        edges=list(itertools.combinations(range(m),2));orders=list(itertools.permutations(range(m)))
        masks=[]
        for order in orders:
            masks.append(sum(1<<k for k,(a,b) in enumerate(edges) if order.index(a)<order.index(b)))
        for mask in range(1<<len(edges)):
            valid=[order for order,preserved in zip(orders,masks) if mask&preserved==mask]
            for priority in itertools.permutations(range(m)):
                rank={v:i for i,v in enumerate(priority)}
                best=min(valid,key=lambda order:tuple(rank[v] for v in order))
                for a,b in zip(best,best[1:]):
                    edge=edges.index(tuple(sorted((a,b))))
                    assert mask&(1<<edge) or rank[a]<rank[b]
                total+=1
    return total


def main():
    d=json.loads((HERE/'result.json').read_bytes())
    for name,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h
    src=json.loads((ROOT/'experiments/pivot_unknown_chart/source.json').read_bytes())
    orbit=json.loads((ROOT/'experiments/pivot_head_gauge/result.json').read_bytes())['records']
    base_rank=signature(src['canonical_chart'],13);base_edges={HEADS[c] for c in src['palette'] if c<66}
    keep=[];finals=[];max_swaps=0;native_sat=native_no=0
    for i,r in enumerate(orbit):
        palette=sorted(r['code_map'][c] for c in src['palette']);expected=passes(r['chart'],palette,13)
        if expected:
            keep.append(r['chart_sha256'])
        c=d['native_kernel_checks'][i]
        assert c['chart']==r['chart'] and c['palette']==palette and c['n']==13 and c['u']==5
        assert c['expected']==expected and (c['status'] in ('OPTIMAL','FEASIBLE'))==expected
        assert c['status'] in ('OPTIMAL','FEASIBLE','INFEASIBLE')
        # Work only with the old-vertex order, independently of chart-relabel code.
        order=sorted(range(1,13),key=lambda v:r['sigma'][v]);swaps=0
        while True:
            k=next((k for k,(a,b) in enumerate(zip(order,order[1:]))
                    if tuple(sorted((a,b))) not in base_edges and base_rank[a]>base_rank[b]),None)
            if k is None:
                break
            before=tuple(base_rank[x] for x in order);order[k],order[k+1]=order[k+1],order[k]
            assert tuple(base_rank[x] for x in order)<before
            swaps+=1;assert swaps<=66
        sigma=[0]*13
        for new,old in enumerate(order,1):
            sigma[old]=new
        chart=[value if value>=78 else PAIRS.index(tuple(sorted(sigma[x] for x in PAIRS[value]))) for value in src['canonical_chart']]
        final_hash=A.digest(chart);n=d['normalizations'][i]
        assert n==dict(initial=r['chart_sha256'],final=final_hash,swaps=swaps)
        finals.append(final_hash);max_swaps=max(max_swaps,swaps)
        decoded=A.decode(src['rows'],chart,13,5,37);assert decoded is not None
        # Check the training-only bijection directly, then apply the frozen mapping.
        mapping={};inverse={}
        for p in TRAIN:
            for x,y in zip(decoded[p],src['canonical_inputs'][p]):
                assert x not in mapping or mapping[x]==y
                assert y not in inverse or inverse[y]==x
                mapping[x]=y;inverse[y]=x
        assert A.digest(mapping)==d['training_alignment_hashes'][i]
        assert [[mapping[x] for x in decoded[p]] for p in RESERVE]==[src['canonical_inputs'][p] for p in RESERVE]
    assert keep==d['local_cut_survivors'] and len(keep)==4 and set(finals)==set(keep)
    for c in d['native_kernel_checks']:
        expected=passes(c['chart'],c['palette'],c['n'])
        assert expected==c['expected'] and c['status'] in ('OPTIMAL','FEASIBLE','INFEASIBLE')
        assert (c['status'] in ('OPTIMAL','FEASIBLE'))==expected
        native_sat+=expected;native_no+=not expected
    assert len(d['native_kernel_checks'])==256
    assert preference_check()==d['preference_cases']==124468
    old=json.loads((ROOT/'experiments/pivot_affine_chart/ambiguity.json').read_bytes())
    pairs=[(a,b) for rr,ss in zip(old['first_witness_train_codes'],old['original_train_codes']) for a,b in zip(rr,ss)]
    assert any(len({b for x,b in pairs if x==a})>1 for a,b in pairs) or any(len({a for a,y in pairs if y==b})>1 for a,b in pairs)
    assert d['nonbijective_old_witness_rejected'] and d['actual_fits']==d['large_recovery_solves']==0
    assert d['base_model']==[40123,100567] and d['reduced_model']==[40544,101073]
    report=dict(status='PASS',source_gauge_keys=216,local_representatives=4,
                independent_preference_cases=124468,native_kernel_sat=native_sat,native_kernel_unsat=native_no,
                normalized_source_cell_replays=223776,frozen_alignment_reserve_cells=216*363,
                max_source_normalization_swaps=max_swaps,old_nonbijective_witness_still_rejected=True,
                native_traces_independently_replayed=False,
                independent_decoder_sha256=hashlib.sha256(DECODER.read_bytes()).hexdigest(),
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
