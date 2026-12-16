import importlib.util
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('contact_core',HERE/'run.py')
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)

def screen(rows,j):
    model,error=core.build(rows,j)
    if error:
        return dict(auxiliary=j,status='EXCLUDED',certificate=error)
    solved,error=core.propagate(model,j,next(iter(rows.values()))[1])
    if error:
        return dict(auxiliary=j,status='EXCLUDED',certificate=error,
                    classes=list(map(len,model['groups'])))
    return dict(auxiliary=j,status='DETERMINED_NECESSITY' if all(n==84 for n in solved['covered']) else 'UNKNOWN',
                covered=solved['covered'],classes=solved['classes'],maps=model['maps'],
                closure_sha256=core.sha256(json.dumps(solved['values'],separators=(',',':')).encode()).hexdigest())

def main():
    audit=json.loads((HERE/'audit.json').read_bytes())
    assert audit['true_keys_retained'] and audit['keys_recovered']==0
    source=core.ROOT/'data/corpus.json';full=json.loads(source.read_bytes())['full']
    assert sum(map(len,full.values()))==1036
    rows={p:full[p] for p in core.TRAIN}
    permutation=list(range(83));random.Random(622999).shuffle(permutation)
    control={p:[permutation[x] for x in row] for p,row in rows.items()}
    actual=[screen(rows,j) for j in range(83)]
    renamed=[screen(control,j) for j in range(83)]
    for j in range(83):
        assert actual[j]['status']==renamed[permutation[j]]['status']
    print('actual',{s:sum(r['status']==s for r in actual) for s in ('EXCLUDED','UNKNOWN','DETERMINED_NECESSITY')})
    print('surviving',[(r['auxiliary'],r.get('covered')) for r in actual if r['status']!='EXCLUDED'])
    paths=[source,HERE/'run.py',HERE/'PLAN.md',HERE/'audit.json',HERE/'SCREEN_PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths},
                actual=actual,control=renamed,control_permutation=permutation,
                fit_panels=core.TRAIN,actual_key_fits=0,necessary_only=True)
    (HERE/'screen.json').write_text(json.dumps(output,separators=(',',':'))+'\n')

if __name__=='__main__':
    main()
