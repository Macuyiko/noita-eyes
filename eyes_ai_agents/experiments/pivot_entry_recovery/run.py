import itertools
import json
import time
from pathlib import Path
import base
import engine
from circuit import Circuit

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]

def main():
    assert not (HERE/'result.json').exists(),'no unchanged repeated recovery'
    start=time.monotonic();corpus=ROOT/'data/corpus.json'
    full=json.loads(corpus.read_bytes())['full'];rows=[full[x] for x in engine.NAMES]
    assert sum(map(len,rows))==1036
    sourcespath=ROOT/'experiments/pivot_matched_stutter/sources.json'
    sources=json.loads(sourcespath.read_bytes())
    # Exhaustive truth table for carrier z = bit OR (!normal AND old).
    carries=0
    for normal,bit,old,z in itertools.product((False,True),repeat=4):
        if bit and not normal:continue
        clauses=[(not bit or z),(normal or not old or z),(not z or bit or not normal),(not z or bit or old)]
        assert all(clauses)==(z==(bit or (not normal and old)));carries+=1
    fixtures=[]
    old=json.loads((ROOT/'experiments/pair_lazy_physics/preflight.json').read_bytes())
    for i,f in enumerate(old['tiny']):
        truth=[q for q in itertools.permutations(range(7)) if not engine.replay.check(f['rows'],q,f['windows'],4)['errors']]
        r=engine.phase(f'tiny{i:02}',f['rows'],f['windows'],4,1,10,1,tinytruths=truth)
        assert r['status'] in ('FULL_PHYSICAL_KEY','NATIVE_UNSAT_UNCERTIFIED')
        assert bool(truth)==(r['status']=='FULL_PHYSICAL_KEY')
        fixtures.append(dict(oracle_count=len(truth),receipt=r))
    known=[]
    for s in sources:
        m=base.build(s['rows'],engine.WINDOWS);c=Circuit(m,s['rows'],engine.WINDOWS)
        c.extend(list(map(len,s['rows'])))
        values=c.assignment(engine.supplied(m,s['rows'],s['chart'],engine.WINDOWS),s['chart'])
        assert all(engine.sat(clause,values) for clause in m['clauses']+c.clauses)
        known.append(dict(seed=s['seed'],variables=c.top,clauses=len(m['clauses'])+len(c.clauses),
                          entry_variables=m['entry']['variables'],entry_clauses=m['entry']['clauses']))
        print('Full known key PASS',s['seed'],known[-1],flush=True)
    files=[corpus,sourcespath,ROOT/'experiments/pivot_matched_stutter/audit.json',
           HERE/'PLAN.md',HERE/'geometry.py',HERE/'replay.py',HERE/'circuit.py',HERE/'engine.py',HERE/'base.py',Path(__file__)]
    hashes={str(p.relative_to(ROOT)):engine.sha(p) for p in files}
    engine.save('preflight.json',dict(carry_truth_assignments=carries,tiny=fixtures,known=known,hashes=hashes))
    out=dict(hashes=hashes,phases=[],actual_unrun=True,complete=False);engine.save('result.json',out)
    for i,s in enumerate(sources):
        r=engine.phase(f'matched_source{i}',s['rows'],engine.WINDOWS,truth=s['chart'])
        out['phases'].append(r);engine.save('result.json',out)
        if r['status']!='FULL_PHYSICAL_KEY':out['stop']='unknown matched-source recovery gate failed';break
    else:
        out['actual_unrun']=False;out['phases'].append(engine.phase('actual',rows,engine.WINDOWS))
        out['stop']='frozen phases completed'
    out.update(complete=True,seconds=time.monotonic()-start);engine.save('result.json',out)

if __name__=='__main__':main()
