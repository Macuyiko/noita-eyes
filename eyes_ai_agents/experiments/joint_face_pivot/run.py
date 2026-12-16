import hashlib
import itertools
import json
from pathlib import Path
import random
import time
import codec
import fitter
import rotation_helper as rotations

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),
           ('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def maps_for(panels):
    out = []
    for a,s,e,b,t in WINDOWS:
        pairs = list(zip(panels[a][s:e],panels[b][t:t+e-s]))
        m = dict(pairs)
        assert len(set(m.values())) == len(m) and all(m[x] == y for x,y in pairs)
        out.append(m)
    return out


def legal(panels,blocks):
    classes = {x:b for b,block in enumerate(blocks) for x in block}
    aux = len(blocks)-1
    for row in panels.values():
        normal = [classes[x] for x in row[1:] if classes[x] != aux]
        if any(x == y for x,y in zip(normal,normal[1:])):
            return False
    return True


def plant(seed,shapes):
    rng = random.Random(seed)
    parent = {(name,p):(name,p) for name,length in shapes.items() for p in range(length)}
    def root(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for a,s,e,b,t in WINDOWS:
        for p in range(e-s):
            x,y = root((a,s+p)),root((b,t+p))
            if x != y:
                parent[max(x,y)] = min(x,y)
    values = {x:rng.randrange(80) for x in sorted({root(x) for x in parent})}
    inputs = {name:[values[root((name,p))] for p in range(length)] for name,length in shapes.items()}
    chart = rng.sample(range(83),83)
    initial = {name:list(zip(rng.sample(range(27),27),[rng.randrange(3) for _ in range(27)])) for name in shapes}
    entry = codec.encrypt(inputs['E1'][:34],initial['E1'])[1]
    card_map = list(range(21))+[22,23,21,25,26,24]
    desired = [(card_map[c],(o+int(c == 0))%3) for c,o in entry]
    w1 = desired[:]
    for selector in reversed(inputs['W1'][:34]):
        codec.reverse_step(w1,selector)
    assert codec.encrypt(inputs['W1'][:34],w1)[1] == desired
    initial['W1'] = w1
    panels = {name:[chart[x] for x in codec.encrypt(word,initial[name])[0]] for name,word in inputs.items()}
    maps = maps_for(panels)
    blocks = [sorted(chart[3*j:3*j+3]) for j in range(27)]+[sorted(chart[81:83])]
    truth = []
    for a,s,e,b,t in WINDOWS:
        first = codec.encrypt(inputs[a][:s],initial[a])[1]
        second = codec.encrypt(inputs[b][:t],initial[b])[1]
        p = [-1]*83
        for (ca,oa),(cb,ob) in zip(first,second):
            for k in range(3):
                p[chart[3*ca+(oa+k)%3]] = chart[3*cb+(ob+k)%3]
        p[chart[81]],p[chart[82]] = chart[81],chart[82]
        truth.append(p)
    assert legal(panels,blocks)
    assert all(all(p[x] == y for x,y in m.items()) for p,m in zip(truth,maps,strict=True))
    return {'seed':seed,'chart':chart,'blocks':blocks,'inputs':inputs,'initials':initial,
            'panels':panels,'maps':maps,'relative_actions':truth}


def tiny():
    rng = random.Random(703)
    full = [{x:((x+1)%3 if x < 3 else x) for x in range(8)},
            {x:(3+(x-3+1)%3 if 3 <= x < 6 else x) for x in range(8)},
            {x:(x+3 if x < 3 else x-3 if x < 6 else x) for x in range(8)}]
    cases = []
    for j in range(8):
        names = rng.sample(range(8),8)
        maps = [{names[x]:names[y] for x,y in m.items()} for m in full]
        sequence = [6,0,3,1,4,2,5,7,0,3] if j < 4 else [6,0,1,3,2,4,0,5,7,1,3]
        panels = {'tiny':[names[x] for x in sequence]}
        count = 0
        for auxiliary in itertools.combinations(range(8),2):
            remaining = sorted(set(range(8))-set(auxiliary))
            for pair in itertools.combinations(remaining[1:],2):
                first = {remaining[0],*pair}
                blocks = [sorted(first),sorted(set(remaining)-first),list(auxiliary)]
                classes = {x:b for b,block in enumerate(blocks) for x in block}
                valid = True
                for m in maps:
                    if any(x != y and (classes[x] == 2 or classes[y] == 2) for x,y in m.items()):
                        valid = False; break
                    images = [{classes[m[x]] for x in block} for block in blocks]
                    if not all(len(s) == 1 for s in images) or {next(iter(s)) for s in images[:2]} != {0,1} or images[2] != {2}:
                        valid = False; break
                count += valid and legal(panels,blocks)
        assert (count > 0) == (j < 4)
        cases.append({'maps':maps,'panels':panels,'partitions':count})
    return cases


def main():
    start = time.monotonic()
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,corpus.values())) == 1036
    sources = [plant(seed,{name:len(row) for name,row in corpus.items()}) for seed in (703000,703001)]
    small = tiny()
    (HERE/'sources.json').write_text(json.dumps(sources,indent=2)+'\n')
    (HERE/'tiny_sources.json').write_text(json.dumps(small,indent=2)+'\n')
    for j,c in enumerate(small):
        f = fitter.fit(c['maps'],[3,3,2],2,f'tiny_{j}',10,1,c['panels'])
        assert (f['status'] in ('OPTIMAL','FEASIBLE')) == (c['partitions'] > 0) and f['status'] != 'UNKNOWN'
        c['fit'] = f
    controls = []; gate = True
    for j,s in enumerate(sources):
        f = fitter.fit(s['maps'],[3]*27+[2],27,f'source_{j}',120,16,s['panels'])
        controls.append(f)
        gate &= f['status'] in ('OPTIMAL','FEASIBLE')
        if not gate:
            break
    maps = maps_for(corpus)
    target = fitter.fit(maps,[3]*27+[2],27,'actual',120,16,corpus) if gate else None
    diagnoses = []
    for source,fit in zip(sources,controls):
        diagnoses.append(rotations.analyze(fit['blocks'],source['maps'],fit['block_actions']) if fit['status'] in ('OPTIMAL','FEASIBLE') else None)
    actual_rotation = rotations.analyze(target['blocks'],maps,target['block_actions']) if target and target['status'] in ('OPTIMAL','FEASIBLE') else None
    result = {'tiny':small,'controls':controls,'control_rotation_diagnostics':diagnoses,'target_admitted':gate,
              'actual_maps':maps,'actual':target,'actual_rotation_diagnostic':actual_rotation,
              'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p)
                        for p in (ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py',HERE/'fitter.py',
                                  HERE/'codec.py',HERE/'rotation_helper.py',HERE/'sources.json',HERE/'tiny_sources.json')}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    if actual_rotation:
        print('actual orientation',actual_rotation['status'],flush=True)


if __name__ == '__main__':
    main()
