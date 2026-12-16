import hashlib
import itertools
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',39,'E2',74,32),('E4',57,'E5',58,33),
           ('E4',68,'W4',71,34),('E1',33,'W1',33,17)]


def close(ops, seed, cap=20000):
    lines = [set(seed)]
    proof = [dict(kind='seed', result=sorted(seed))]
    active = [0]
    steps = 0
    while True:
        changed = False
        for k in list(active):
            for j, op in enumerate(ops):
                image = {op[x] for x in lines[k] if x in op}
                if len(image) < 2 or any(image <= lines[h] for h in active):
                    continue
                lines.append(image)
                proof.append(dict(kind='image', parent=k, op=j, result=sorted(image)))
                active.append(len(lines)-1)
                changed = True
                # A merge can expose another two-point intersection, so repeat.
                again = True
                while again:
                    again = False
                    for a, b in itertools.combinations(active, 2):
                        if len(lines[a] & lines[b]) >= 2:
                            union = lines[a] | lines[b]
                            lines.append(union)
                            proof.append(dict(kind='merge', parents=[a,b], result=sorted(union)))
                            active.remove(a); active.remove(b)
                            active.append(len(lines)-1)
                            again = True
                            break
                if len(lines[active[-1]]) > 9:
                    return dict(status='CAPACITY_CONTRADICTION', proof=proof,
                                active=active, max_line=len(lines[active[-1]]))
                steps += 1
                if len(lines) >= cap:
                    return dict(status='UNKNOWN_CAP', proof=proof, active=active)
                if k not in active:
                    break
        if not changed:
            return dict(status='FIXED_POINT', proof=proof, active=active,
                        max_line=max(map(len, lines)), updates=steps)


def maps(rows):
    direct = []
    for a,s,b,t,n in WINDOWS:
        pairs = list(zip(rows[a][s+1:s+n], rows[b][t+1:t+n]))
        op = dict(pairs)
        assert all(op[x] == y for x,y in pairs) and len(set(op.values())) == len(op)
        direct.append(op)
    ops = direct + [{y:x for x,y in p.items()} for p in direct]
    component = {13}
    while True:
        more = component | {p[x] for p in ops for x in component if x in p}
        if more == component:
            break
        component = more
    seed = {x for x,y in direct[3].items() if x == y and x in component}
    assert len(component) == 68 and len(seed) == 8
    assert direct[3][51] == 26 and direct[3][26] == 20
    return ops, seed, sorted(component)


def add(a,b):
    return ((a%3+b%3)%3)+3*((a//3+b//3)%3)


def neg(a):
    return (-a%3)+3*(-(a//3)%3)


def mul(a,b):
    # F3[i], i^2=-1=2, an irreducible quadratic extension.
    return (a%3*(b%3)+2*(a//3)*(b//3))%3+3*((a%3*(b//3)+(a//3)*(b%3))%3)


def collinear(points):
    points = list(points)
    if len(points) < 3:
        return True
    x,y = points[:2]
    dx,dy = add(y[0],neg(x[0])),add(y[1],neg(x[1]))
    return all(mul(dx,add(z[1],neg(x[1]))) == mul(dy,add(z[0],neg(x[0]))) for z in points)


def plant(seed):
    rng = random.Random(seed)
    labels = rng.sample(range(83),81)
    points = [(x,y) for x in range(9) for y in range(9)]
    point = dict(zip(labels,points))
    label = {p:x for x,p in point.items()}
    line = {label[x,0] for x in range(8)}
    ops = []
    for j in range(4):
        if j == 3:
            a,b,c,d,u,v = 1,1,0,1,0,0
        else:
            while True:
                a,b,c,d = [rng.randrange(9) for _ in range(4)]
                if add(mul(a,d),neg(mul(b,c))) != 0:
                    break
            u,v = rng.randrange(9),rng.randrange(9)
        op = {}
        domain = labels if j == 3 else rng.sample(labels, 35)
        for x in domain:
            p,q = point[x]
            dest = (add(add(mul(a,p),mul(b,q)),u),add(add(mul(c,p),mul(d,q)),v))
            op[x] = label[dest]
        assert len(set(op.values())) == len(op)
        ops.append(op)
    ops += [{v:k for k,v in p.items()} for p in ops[:]]
    return ops,line,point


def replay(ops, seed, result, geometry=None):
    sets = []
    for step in result['proof']:
        if step['kind'] == 'seed':
            expected = set(seed)
        elif step['kind'] == 'image':
            p = ops[step['op']]
            expected = {p[x] for x in sets[step['parent']] if x in p}
            assert len(expected) >= 2
        else:
            a,b = (sets[i] for i in step['parents'])
            assert len(a & b) >= 2
            expected = a | b
        assert sorted(expected) == step['result']
        if geometry is not None:
            assert collinear([geometry[x] for x in expected])
        sets.append(expected)
    assert max(map(len,sets)) == result['max_line']
    return len(sets)


def main():
    rows = json.loads((ROOT/'data/corpus.json').read_bytes())['full']
    assert len(rows) == 9 and sum(map(len,rows.values())) == 1036
    controls = []
    for i in range(16):
        ops,seed,geometry = plant(625000+i)
        result = close(ops,seed)
        assert result['status'] == 'FIXED_POINT'
        replay(ops,seed,result,geometry)
        controls.append(dict(seed=625000+i, status=result['status'],
                             steps=len(result['proof']), max_line=result['max_line']))
    negative_ops = [{0:0,1:1,2:8,3:9}]
    negative = close(negative_ops,set(range(8)))
    assert negative['status'] == 'CAPACITY_CONTRADICTION'
    replay(negative_ops,set(range(8)),negative)
    ops,seed,component = maps(rows)
    actual = close(ops,seed)
    replay(ops,seed,actual)
    invariances = []
    for i in range(16):
        rename = random.Random(625100+i).sample(range(83),83)
        transported = [{rename[x]:rename[y] for x,y in p.items()} for p in ops]
        renamed = close(transported,{rename[x] for x in seed})
        replay(transported,{rename[x] for x in seed},renamed)
        assert renamed['status'] == actual['status']
        assert renamed['max_line'] == actual['max_line']
        invariances.append(renamed['status'])
    files = [ROOT/'data/corpus.json', HERE/'PLAN.md', Path(__file__)]
    out = dict(hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files},
               coordinates='zero-based header-inclusive half-open',windows=WINDOWS,
               full_corpus_symbols=1036, ops=ops, seed=sorted(seed),component=component,
               actual=actual, controls=controls, negative=negative,
               global_renaming_invariances=invariances)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(dict(status=actual['status'], max_line=actual.get('max_line'),
                         proof_steps=len(actual['proof']), controls=controls)))


if __name__ == '__main__':
    main()
