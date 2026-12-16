import gzip
import importlib.util
import itertools
import json
import random
import time
from pathlib import Path
import pycryptosat
import master
import order

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def sat(clause,values):return any(values[abs(v)]==(v>0) for v in clause)
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n')

def phase(name,rows,windows,n=13,aux=5,limit=180,truth=None):
    start=time.monotonic();deadline=start+limit;m=master.build(rows,windows,n,aux)
    solver=pycryptosat.Solver(threads=16)
    for clause in m['clauses']:solver.add_clause(clause)
    blob=master.geometry.dimacs(m)
    with gzip.open(HERE/(name+'.cnf.gz'),'wb') as f:f.write(blob)
    known=None
    if truth:
        chart,deck=truth;known=master.assignment(m,rows,windows,chart,deck)
        assert all(sat(c,known) for c in m['clauses'])
    records=[];seen=set();native=0;status='UNKNOWN_BUDGET';key=None
    while time.monotonic()<deadline:
        t=time.monotonic();answer,values=solver.solve(time_limit=max(.001,deadline-t));elapsed=time.monotonic()-t;native+=elapsed
        if answer is not True:status='NATIVE_MASTER_UNSAT_NOT_CERTIFIED' if answer is False else 'UNKNOWN_MASTER';break
        assert all(sat(c,values) for c in m['clauses'])
        chart=[next(s for s,z in enumerate(vs) if values[z]) for vs in m['q']]
        canonical,_=master.canonical(chart,n);assert canonical==chart
        chartid=order.canonical(chart);assert chartid not in seen;seen.add(chartid)
        i=len(records);modelpath=HERE/f'{name}_{i:04}.model.json.gz'
        with gzip.open(modelpath,'wt') as f:json.dump(list(values),f)
        remaining=deadline-time.monotonic()
        if remaining<=0:status='UNKNOWN_BUDGET';break
        r=order.solve(f'{name}_oracle{i:04}',rows,chart,windows,n,min(30,remaining))
        rec=dict(iteration=i,chart=chart,chart_sha256=chartid,master_seconds=elapsed,
                 model_sha256=order.sha(modelpath),oracle=r)
        records.append(rec)
        if 'deck' in r:
            assert order.physical(rows,chart,r['deck'],windows,n) is not None
            status='FULL_PHYSICAL_KEY';key=dict(chart=chart,deck=r['deck'],commands=r['commands']);break
        if r['status']!='INFEASIBLE':status='UNKNOWN_ORDER_ORACLE';break
        cut=[-m['q'][c][slot] for c,slot in enumerate(chart)]
        if known is not None:assert sat(cut,known)
        solver.add_clause(cut);m['clauses'].append(cut);rec['native_dependent_chart_cut']=cut
    out=dict(name=name,status=status,seconds=time.monotonic()-start,master_native_seconds=native,
             records=records,key=key,n=n,aux=aux,windows=windows,
             input_sha256=order.canonical(rows),base_variables=m['top'],
             base_clauses=len(m['clauses'])-sum('native_dependent_chart_cut' in r for r in records),
             cnf_sha256=__import__('hashlib').sha256(blob).hexdigest(),extra=m['extra'])
    save(name+'.json',out)
    print(name,status,'seconds',round(out['seconds'],3),'geometries',len(records),flush=True)
    return out

def main():
    assert not (HERE/'result.json').exists(),'no repeat'
    start=time.monotonic();corpus=ROOT/'data/corpus.json';full=json.loads(corpus.read_bytes())['full']
    rows=[full[p] for p in order.NAMES];assert sum(map(len,rows))==1036
    sourcespath=ROOT/'experiments/pivot_matched_stutter/sources.json';paired=json.loads(sourcespath.read_bytes())[0]
    generatorpath=ROOT/'experiments/pivot_matched_stutter/run.py'
    spec=importlib.util.spec_from_file_location('frozen_source',generatorpath);G=importlib.util.module_from_spec(spec);spec.loader.exec_module(G)
    fresh=G.source(753000,list(map(len,rows)),rows[0][34:50],time.monotonic()+120)
    sources=[paired,fresh];save('sources.json',sources)
    old=json.loads((ROOT/'experiments/pair_lazy_physics/preflight.json').read_bytes())['tiny'];tiny=[]
    # Complete n4card-gauge reduction: 7!/4! =210canonical charts.
    canonicalcharts={tuple(master.canonical(q,4)[0]) for q in itertools.permutations(range(7))}
    assert len(canonicalcharts)==210
    for i,f in enumerate(old):
        keys=[]
        for q in sorted(canonicalcharts):
            for deck in itertools.permutations(range(4)):
                if order.physical(f['rows'],q,deck,f['windows'],4) is not None:keys.append((q,deck))
        r=phase(f'tiny{i:02}',f['rows'],f['windows'],4,1,15)
        assert r['status'] in ('FULL_PHYSICAL_KEY','NATIVE_MASTER_UNSAT_NOT_CERTIFIED')
        assert (r['key'] is not None)==bool(keys)
        tiny.append(dict(oracle_keys=len(keys),receipt=r))
    known=[];rng=random.Random(753999)
    for s in sources:
        chart,rename=master.canonical(s['chart'],13);deck=rename
        assert order.physical(s['rows'],chart,deck,order.W,13) is not None
        m=master.build(s['rows'],order.W);v=master.assignment(m,s['rows'],order.W,chart,deck)
        assert all(sat(c,v) for c in m['clauses'])
        for _ in range(32):
            p=rng.sample(range(13),13);pairs=list(itertools.combinations(range(13),2));index={p:i for i,p in enumerate(pairs)}
            q=[index[tuple(sorted(p[x] for x in pairs[z]))] if z<78 else z for z in s['chart']]
            assert master.canonical(q,13)[0]==chart
        known.append(dict(seed=s['seed'],canonical_chart=chart,canonical_deck=deck,variables=m['top'],clauses=len(m['clauses'])))
    files=[corpus,sourcespath,generatorpath,HERE/'sources.json',HERE/'PLAN.md',HERE/'geometry.py',HERE/'master.py',HERE/'order.py',Path(__file__)]
    hashes={str(p.relative_to(ROOT)):order.sha(p) for p in files}
    save('preflight.json',dict(tiny=tiny,known=known,canonical_tiny_charts=210,hashes=hashes))
    out=dict(hashes=hashes,phases=[],actual_unrun=True,complete=False);save('result.json',out)
    for i,s in enumerate(sources):
        q=known[i];r=phase(f'source{i}',s['rows'],order.W,truth=(q['canonical_chart'],q['canonical_deck']))
        out['phases'].append(r);save('result.json',out)
        if r['status']!='FULL_PHYSICAL_KEY':out['stop']='unknown-source recovery gate failed';break
    else:
        out['actual_unrun']=False;out['phases'].append(phase('actual',rows,order.W));out['stop']='frozen phases completed'
    out.update(complete=True,seconds=time.monotonic()-start);save('result.json',out)

if __name__=='__main__':main()
