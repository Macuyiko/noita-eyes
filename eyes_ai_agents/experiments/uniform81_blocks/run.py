import hashlib
import itertools
import json
from pathlib import Path
import random
import time
import fitter
import closure_helper as C

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def integer(maps):
    return [{int(k):v for k,v in m.items()} for m in maps]


def plant(seed,k,b):
    rng = random.Random(seed)
    chart = rng.sample(range(83),83)
    inverse = {v:x for x,v in enumerate(chart)}
    actions = []
    for j in range(4):
        rows = rng.sample(range(k),k) if j < 3 else list(range(k))
        inner = [rng.sample(range(b),b) for _ in range(k)] if j < 3 else [list(range(b)) for _ in range(k)]
        if j == 3:
            inner[0][:3] = [1,2,0]
            inner[1][:3] = [1,2,0]
        aux = rng.sample(range(2),2) if j < 3 else [0,1]
        actions.append([b*rows[r]+inner[r][c] for r in range(k) for c in range(b)]+[81+x for x in aux])
    full = [{x:inverse[p[slot]] for x,slot in enumerate(chart)} for p in actions]
    maps = [{x:m[x] for x in rng.sample(range(83),size)} for m,size in zip(full[:3],(26,29,27))]
    m = full[-1]
    fixed = rng.sample([x for x in range(83) if chart[x] < 81 and m[x] == x],8)+[inverse[81],inverse[82]]
    head = next(x for x in rng.sample(range(83),83) if len({x,m[x],m[m[x]]}) == 3)
    chain = {head,m[head],m[m[head]]}
    other = next(x for x in rng.sample(range(83),83) if m[x] != x and x not in chain and m[x] not in chain)
    maps.append({**{x:x for x in fixed},head:m[head],m[head]:m[m[head]],other:m[other]})
    return {'seed':seed,'block_count':k,'block_size':b,'chart':chart,'actions':actions,'maps':maps}


def actual():
    rows = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values())) == 1036
    maps = []
    for a,s,e,b,t in [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
                      ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]:
        pairs = list(zip(rows[a][s:e],rows[b][t:t+e-s]))
        m = dict(pairs)
        assert len(set(m.values())) == len(m) and all(m[x] == y for x,y in pairs)
        maps.append(m)
    core = fitter.components(maps,83)[0]
    assert len(core) == 68
    selected = [{x:y for x,y in m.items() if x in core} for m in maps]
    return maps,core,selected


def main():
    start = time.monotonic()
    dimensions = [(3,27),(27,3)]
    sources = {f'{k}x{b}':[plant(699000+2*j+i,k,b) for i in range(2)]
               for j,(k,b) in enumerate(dimensions)}
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    # Exact tiny fixtures and encoding gates already fully exposed, no blind claim.
    old = json.loads((ROOT/'experiments/block_wreath/result.json').read_text())
    tiny = []
    for j,c in enumerate(old['tiny']):
        f = fitter.fit(integer(c['maps']),[3,3],2,f'tiny_{j}',10,1)
        assert (f['status'] in ('OPTIMAL','FEASIBLE')) == (c['feasible_partitions'] > 0)
        assert f['status'] != 'UNKNOWN'
        tiny.append(f)
    raw,labels,maps = actual()
    bounds = C.bounds(maps,labels)
    outcomes = {}
    for k,b in dimensions:
        name = f'{k}x{b}'
        controls = []
        for s in sources[name]:
            source_core = fitter.components(s['maps'],83)[0]
            source_maps = [{x:y for x,y in m.items() if x in source_core} for m in s['maps']]
            bound = C.bounds(source_maps,source_core)
            for x,y,minimum in bound:
                if s['chart'][x]//b == s['chart'][y]//b:
                    assert minimum <= b
            q = C.clique(source_core,[(x,y) for x,y,m in bound if m > b],target=k+1)
            assert q['clique'] is None
            controls.append({'bounds':bound,'clique':q})
        q = C.clique(labels,[(x,y) for x,y,m in bounds if m > b],target=k+1)
        proof = []
        if q['clique']:
            for pair in itertools.combinations(q['clique'],2):
                groups,trace = C.closure(maps,labels,pair,True)
                assert max(map(len,groups)) > b
                proof.append({'initial':pair,'groups':groups,'trace':trace})
        fits,target = [],None
        if not q['clique']:
            for i,s in enumerate(sources[name]):
                f = fitter.fit(s['maps'],[b]*k+[2],k,f'{name}_source_{i}',120,16)
                fits.append(f)
                if f['status'] not in ('OPTIMAL','FEASIBLE'):
                    break
            gate = len(fits) == 2 and all(f['status'] in ('OPTIMAL','FEASIBLE') for f in fits)
            if gate:
                target = fitter.fit(raw,[b]*k+[2],k,f'{name}_actual',120,16)
        outcomes[name] = {'block_count':k,'block_size':b,'controls':controls,'clique':q,
                          'certificates':proof,'fits':fits,'actual_fit':target}
        print(name,'clique',q['clique'],'native',target['status'] if target else 'UNRUN',flush=True)
    paths = [ROOT/'data/corpus.json',ROOT/'experiments/block_wreath/result.json',HERE/'PLAN.md',
             HERE/'run.py',HERE/'fitter.py',HERE/'closure_helper.py',HERE/'sources.json']
    result = {'tiny':tiny,'raw_maps':raw,'core_labels':labels,'bounds':bounds,'outcomes':outcomes,
              'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__ == '__main__':
    main()
