import hashlib
import itertools
import json
from pathlib import Path
import time
import fitter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT/'experiments/block_wreath'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def core_model(maps):
    core = fitter.components(maps,83)[0]
    assert len(core) > 2
    index = {x:k for k,x in enumerate(core)}
    selected = [{index[x]:index[y] for x,y in m.items() if x in index} for m in maps]
    return {'raw_labels':core,'latent_vertices':list(range(len(core),81)),'maps':selected}


def outside_completion(raw,model,fit):
    classes = {model['raw_labels'][k]:int(fit['classes'][str(k)]) for k in range(len(model['raw_labels']))}
    outside = sorted(set(range(83))-set(classes))
    residual = [9-sum(b == j for b in classes.values()) for j in range(9)]
    q = fit['block_actions']
    extra = [{x:y for x,y in m.items() if x in outside} for m in raw]
    constrained = sorted({v for m in extra for pair in m.items() for v in pair})
    assert len(outside) == 15 and sum(residual) == 13
    cases,nodes = 0,0
    for auxiliary in itertools.combinations(outside,2):
        aux = set(auxiliary)
        if any((x in aux) != (y in aux) for m in extra for x,y in m.items()):
            continue
        cases += 1
        targets = [x for x in constrained if x not in aux]
        partial = {}
        remaining = residual[:]
        def search(k):
            nonlocal nodes
            nodes += 1
            if k == len(targets):
                return dict(partial)
            x = targets[k]
            for b in range(9):
                if remaining[b] == 0:
                    continue
                partial[x] = b
                good = True
                for j,m in enumerate(extra):
                    for u,v in m.items():
                        if u in partial and v in partial and q[j][partial[u]] != partial[v]:
                            good = False
                if good:
                    remaining[b] -= 1
                    result = search(k+1)
                    remaining[b] += 1
                    if result is not None:
                        return result
                partial.pop(x)
            return None
        assigned = search(0)
        if assigned is not None:
            full = dict(classes)
            full.update({x:9 for x in aux})
            full.update(assigned)
            spare = [9-sum(v == b for v in full.values()) for b in range(9)]
            for x in outside:
                if x not in full:
                    b = next(b for b in range(9) if spare[b])
                    full[x] = b
                    spare[b] -= 1
            block_actions = [p+[9] for p in q]
            blocks,permutations = fitter.lift(raw,full,block_actions,[9]*9+[2])
            return {'status':'FULL_COMPLETION','auxiliary':list(aux),'classes':full,'blocks':blocks,
                    'block_actions':block_actions,'permutations':permutations,'aux_cases':cases,'nodes':nodes}
    return {'status':'NO_EXTENSION_FIXED_WITNESS','aux_cases':cases,'nodes':nodes}


def main():
    start = time.monotonic()
    old = json.loads((OLD/'result.json').read_text())
    tiny = []
    for j,c in enumerate(old['tiny']):
        f = fitter.fit(integer(c['maps']),[3,3],2,f'tiny_{j}',10,1)
        assert (f['status'] in ('OPTIMAL','FEASIBLE')) == (c['feasible_partitions'] > 0)
        assert f['status'] != 'UNKNOWN'
        tiny.append(f)
    sources = json.loads((OLD/'sources.json').read_text())
    controls,models = [],[]
    gate = True
    for j,s in enumerate(sources):
        model = core_model(integer(s['maps']))
        models.append(model)
        f = fitter.fit(model['maps'],[9]*9,9,f'source_{j}',120,16)
        controls.append(f)
        gate &= f['status'] in ('OPTIMAL','FEASIBLE')
        if not gate:
            break
    raw = integer(old['actual_maps'])
    model = core_model(raw)
    actual = fitter.fit(model['maps'],[9]*9,9,'actual',120,16) if gate else None
    completion = outside_completion(raw,model,json.loads(json.dumps(actual))) if actual and actual['status'] in ('OPTIMAL','FEASIBLE') else None
    result = {'tiny':tiny,'controls':controls,'control_models':models,'target_admitted':gate,
              'actual_model':model,'actual':actual,'completion':completion,'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p)
                        for p in (ROOT/'data/corpus.json',OLD/'result.json',OLD/'sources.json',
                                  HERE/'PLAN.md',HERE/'run.py',HERE/'fitter.py')}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    if completion:
        print('completion',completion['status'],completion['aux_cases'],completion['nodes'],flush=True)


if __name__ == '__main__':
    main()
