import hashlib,itertools,json,subprocess,time
from pathlib import Path
from pysat.solvers import Solver
import kernel
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
T9=list(itertools.combinations(range(9),3));M9=[sum(1<<c for c in t) for t in T9]
W=[('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]

def paths(rows):
    out={}
    for n,row in rows.items():
        loc=list(range(1,84));blank=0;a=[]
        for c in row:
            q=loc[c];a.append((blank,q));loc[c],blank=blank,q
        out[n]=a
    return out

def possible(masks,n):
    scores=[sum(int(mask>>c&1)<<i for i,mask in enumerate(masks[:-1])) for c in range(n)]
    target={c for c in range(n) if masks[-1]>>c&1}
    blocks=[[c for c in range(n) if scores[c]==s] for s in sorted(set(scores),reverse=True)]
    options=[()];offset=0
    for b in blocks:
        options=[a+p for a in options for p in itertools.combinations(range(offset,offset+len(b)),len(set(b)&target))];offset+=len(b)
    bad=set(map(tuple,kernel.build(n,len(masks)-1)['forbidden']))
    return [p for p in options if p not in bad]

def main():
    begin=time.perf_counter();rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    m5=kernel.build(5,2);t5=list(itertools.combinations(range(5),3));masks5=[sum(1<<c for c in t) for t in t5]
    fixtures=[]
    with Solver(name='g4',bootstrap_with=m5['clauses']) as solver:
        for triple in itertools.product(masks5,repeat=3):
            expected=False
            for initial in itertools.permutations(range(5)):
                head=list(initial)
                for mask in triple[:-1]:head=[c for c in head if mask>>c&1]+[c for c in head if not mask>>c&1]
                pos=tuple(i for i,c in enumerate(head) if triple[-1]>>c&1)
                if pos not in m5['forbidden']:expected=True;break
            got=solver.solve(assumptions=kernel.assumptions(m5,triple));assert got==expected
            if got:
                signed=set(solver.get_model());assert all(any(v in signed for v in c) for c in m5['clauses'])
            fixtures.append([list(triple),got])
    (HERE/'tiny.json').write_text(json.dumps(fixtures)+'\n')
    model=kernel.build();assert model['top']==171 and len(model['clauses'])==2410
    supplied=json.loads((ROOT/'experiments/triple_action_cnf/supplied.json').read_bytes())
    source=json.loads((ROOT/'experiments/moving_triple_blank/sources.json').read_bytes())
    source_receipts=[]
    with Solver(name='g4',bootstrap_with=model['clauses']) as solver:
        for j,s in enumerate(source):
            chart=supplied[j]['chart'];traces=paths(s['panels']);count=0
            for n,path in traces.items():
                for start in range(len(path)-4):
                    masks=[chart[q] for _,q in path[start:start+5]]
                    assert solver.solve(assumptions=kernel.assumptions(model,masks))
                    signed=set(solver.get_model());assert all(any(v in signed for v in c) for c in model['clauses'])
                    count+=1
            source_receipts.append(dict(source=j,windows=count))
    cert=json.loads((ROOT/'experiments/triple_partial_suffix/certificate.json').read_bytes())
    negative=[c['mask'] for c in cert['cells']];units=kernel.assumptions(model,negative)
    raw=kernel.dimacs(model,units);(HERE/'negative.cnf').write_bytes(raw)
    with Solver(name='g4',bootstrap_with=model['clauses']+[[u] for u in units],with_proof=True) as solver:
        assert solver.solve() is False
        proof='\n'.join(solver.get_proof())+'\n';(HERE/'negative.drup').write_text(proof)
    trim=ROOT/'experiments/ordered_unsat_proof/drat-trim.exe'
    verified=subprocess.run([str(trim),str(HERE/'negative.cnf'),str(HERE/'negative.drup')],capture_output=True,text=True,timeout=30)
    (HERE/'proof_check.log').write_text(verified.stdout+verified.stderr)
    assert verified.returncode==0 and 'VERIFIED' in verified.stdout
    coverage=[];ref=ROOT/'experiments/triple_physical_refinement'
    for name in ['actual','source1']:
        rr=json.loads((ref/(name+'_result.json')).read_bytes());data=json.loads((ref/'inputs.json').read_bytes())['datasets'][name]
        traces=paths(data['full']);active={0}
        for wi in [0,2,3]:
            a,s,e,b,t=W[wi]
            for k in range(e-s):active.update(traces[a][s+k]+traces[b][t+k])
        with Solver(name='g4',bootstrap_with=model['clauses']) as solver:
            for rec in rr['iterations']:
                if rec['native_status']!='SAT':continue
                chart=json.loads((ref/rec['model']).read_bytes())['chart'];first=None;firstactive=None
                for n,path in traces.items():
                    for start in range(len(path)-4):
                        tokens=[q for _,q in path[start:start+5]];masks=[chart[q] for q in tokens]
                        # Direct score screen, then native UNSAT confirmation
                        # for each selected first certificate.
                        if possible(masks,9):continue
                        entry=dict(panel=n,start=start,tokens=tokens,masks=masks)
                        if first is None:
                            assert solver.solve(assumptions=kernel.assumptions(model,masks)) is False;first=entry
                        if firstactive is None and all(q in active for q in tokens):
                            assert solver.solve(assumptions=kernel.assumptions(model,masks)) is False;firstactive=entry
                coverage.append(dict(dataset=name,proposal=rec['iteration'],model=rec['model'],first=first,active_first=firstactive))
    assert time.perf_counter()-begin<180
    files=['data/corpus.json','experiments/triple_action_cnf/supplied.json','experiments/moving_triple_blank/sources.json',
        'experiments/triple_partial_suffix/certificate.json','experiments/triple_physical_refinement/inputs.json',
        'experiments/triple_physical_refinement/actual_result.json','experiments/triple_physical_refinement/source1_result.json',
        'experiments/ordered_unsat_proof/drat-trim.exe','experiments/ordered_unsat_proof/drat-trim.c',
        'experiments/triple_window_kernel/PLAN.md','experiments/triple_window_kernel/kernel.py',
        'experiments/triple_window_kernel/run.py']
    out=dict(hashes={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in files},
        elapsed=time.perf_counter()-begin,tiny_cases=len(fixtures),source_receipts=source_receipts,
        variables=model['top'],clauses=len(model['clauses']),attachment_clauses=len(kernel.build(cardinality=False)['clauses']),
        negative_cnf_sha256=hashlib.sha256(raw).hexdigest(),negative_proof_sha256=hashlib.sha256((HERE/'negative.drup').read_bytes()).hexdigest(),
        coverage=coverage)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(elapsed=out['elapsed'],source_receipts=source_receipts,
        coverage={n:dict(total=sum(c['dataset']==n for c in coverage),full_rejected=sum(c['dataset']==n and c['first'] is not None for c in coverage),
        active_rejected=sum(c['dataset']==n and c['active_first'] is not None for c in coverage)) for n in ['actual','source1']}),indent=2))

if __name__=='__main__':main()
