import importlib.util
import itertools
import json
from hashlib import sha256
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
spec=importlib.util.spec_from_file_location('independent_turnover_audit',HERE/'audit.py')
base=importlib.util.module_from_spec(spec);spec.loader.exec_module(base)

def main():
    source=HERE/'sat.json'
    result,checked=base.audit_record(source)
    assert result['exposed_same_plant_diagnostic']
    old=json.loads((HERE/'result.json').read_bytes())
    assert result['plant']['rows']==old['plant']['rows'] and result['plant']['word']==old['plant']['word']
    p=result['plant'];aux=p['auxiliary'];total=84
    history=base.inverse_history(p['rows'],aux,total)
    pairs=list(itertools.combinations(range(total),2));ids={p:i+1 for i,p in enumerate(pairs)}
    true_l,true_k=base.pairings(p['word'],aux)
    clauses=set();h=sha256()
    for inverse in history.values():
        for a,b in pairs:
            mapped=tuple(sorted((inverse[a],inverse[b])))
            clause=-ids[a,b],-(len(pairs)+ids[mapped])
            if clause in clauses:
                continue
            clauses.add(clause);h.update(f'{clause[0]},{clause[1]}\n'.encode())
            assert not (true_l[a]==b and true_k[mapped[0]]==mapped[1])
    fit=p['fit']
    assert len(clauses)==fit['upfront_binary'] and h.hexdigest()==fit['upfront_sha256']
    assert len(fit['trace'])<=512
    # All returned candidate arrays must satisfy every supplied binary clause.
    for item in fit['trace']:
        if 'mate' not in item:
            continue
        # Checking only the selected L edge at each vertex is enough: all
        # other binary clauses have a false L literal already.
        l=item['mate'];k=item['initial_contact']
        for inverse in history.values():
            assert all(k[inverse[a]]!=inverse[l[a]] for a in range(total))
    paths=[source,HERE/'SAT_PLAN.md',HERE/'sat.py',HERE/'audit.py',Path(__file__),ROOT/'data/corpus.json']
    out=dict(hashes={str(p.relative_to(ROOT)):base.digest(p) for p in paths},
             tiny_oracles=12,upfront_binary_clauses=len(clauses),
             candidates=len(fit['trace']),same_exposed_plant=True,**checked)
    (HERE/'sat_audit.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k!='hashes'}))

if __name__=='__main__':
    main()
