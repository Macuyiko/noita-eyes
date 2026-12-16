from collections import Counter,deque
import hashlib
import itertools
import json
from pathlib import Path
import random
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def component(maps,total):
    graph = {x:set() for x in range(total)}
    for m in maps:
        for x,y in m.items():
            graph[x].add(y); graph[y].add(x)
    todo,groups = set(graph),[]
    while todo:
        found,queue = {min(todo)},[min(todo)]
        while queue:
            for x in graph[queue.pop()]-found:
                found.add(x); queue.append(x)
        groups.append(sorted(found)); todo -= found
    return max(groups,key=len)


def inverse(matrix):
    n = len(matrix)
    a = [row[:]+[int(i == j) for j in range(n)] for i,row in enumerate(matrix)]
    for j in range(n):
        p = next(k for k in range(j,n) if a[k][j])
        a[p],a[j] = a[j],a[p]
        multiplier = pow(a[j][j],-1,3)
        a[j] = [x*multiplier%3 for x in a[j]]
        for i in range(n):
            if i != j:
                multiple = a[i][j]
                a[i] = [(x-multiple*y)%3 for x,y in zip(a[i],a[j])]
    return [row[n:] for row in a]


def analyze(maps,labels,capacity):
    g = len(maps)
    adjacency = {x:[] for x in labels}
    for j,m in enumerate(maps):
        for x,y in m.items():
            adjacency[x].append((y,j,1)); adjacency[y].append((x,j,-1))
    root = min(labels)
    paths,coefficients = {root:[]},{root:[0]*g}
    queue = deque([root])
    while queue:
        x = queue.popleft()
        for y,j,sign in adjacency[x]:
            if y in paths:
                continue
            paths[y] = paths[x]+[[j,sign,x,y]]
            coefficients[y] = coefficients[x][:]
            coefficients[y][j] = (coefficients[y][j]+sign)%3
            queue.append(y)
    assert set(paths) == set(labels)
    basis,selected = {},[]
    for j,m in enumerate(maps):
        for x,y in m.items():
            row = [(coefficients[x][i]+int(i == j)-coefficients[y][i])%3 for i in range(g)]
            reduced = row[:]
            for pivot,b in sorted(basis.items()):
                multiple = reduced[pivot]
                reduced = [(a-multiple*c)%3 for a,c in zip(reduced,b)]
            if not any(reduced):
                continue
            pivot = next(i for i,x in enumerate(reduced) if x)
            factor = pow(reduced[pivot],-1,3)
            basis[pivot] = [x*factor%3 for x in reduced]
            walk = paths[x]+[[j,1,x,y]]+[[k,-sign,b,a] for k,sign,a,b in reversed(paths[y])]
            selected.append({'coefficients':row,'walk':walk})
    decisions,survivors = [],[]
    for delta in itertools.product(range(3),repeat=g):
        conflict = next((i for i,r in enumerate(selected) if sum(a*b for a,b in zip(r['coefficients'],delta))%3),None)
        if conflict is not None:
            decisions.append({'delta':delta,'reason':'LOOP','loop':conflict})
            continue
        phases = {x:sum(a*b for a,b in zip(coefficients[x],delta))%3 for x in labels}
        assert all((phases[y]-phases[x]-delta[j])%3 == 0 for j,m in enumerate(maps) for x,y in m.items())
        counts = [sum(v == p for v in phases.values()) for p in range(3)]
        if max(counts) > capacity:
            decisions.append({'delta':delta,'reason':'CAPACITY','counts':counts})
        else:
            survivors.append({'delta':delta,'phases':phases,'counts':counts})
            decisions.append({'delta':delta,'reason':'SURVIVES','counts':counts})
    matrix = [s['coefficients'] for s in selected]
    return {'status':'PHASE_CAPACITY_EXCLUDED' if not survivors else 'NO_PHASE_OBSTRUCTION',
            'labels':labels,'capacity':capacity,'rank':len(basis),'loops':selected,
            'inverse':inverse(matrix) if len(basis) == g else None,'root':root,
            'paths':paths,'decisions':decisions,'survivors':survivors}


def plant(seed):
    rng = random.Random(seed)
    chart = rng.sample(range(83),83)
    index = {slot:x for x,slot in enumerate(chart)}
    delta = [1,rng.randrange(3),rng.randrange(3),0]
    actions = []
    for j in range(4):
        cards = rng.sample(range(27),27) if j < 3 else list(range(24))+[25,26,24]
        aux = rng.sample(range(2),2) if j < 3 else [0,1]
        actions.append([3*cards[a]+(b+delta[j])%3 for a in range(27) for b in range(3)]+[81+x for x in aux])
    full = [{x:index[p[slot]] for x,slot in enumerate(chart)} for p in actions]
    maps = [{x:m[x] for x in rng.sample(range(83),size)} for m,size in zip(full[:3],(26,29,27))]
    m = full[3]
    fixed = rng.sample([x for x in range(83) if chart[x] < 81 and m[x] == x],8)+[index[81],index[82]]
    head = next(x for x in rng.sample(range(83),83) if len({x,m[x],m[m[x]]}) == 3)
    chain = {head,m[head],m[m[head]]}
    other = next(x for x in rng.sample(range(83),83) if m[x] != x and x not in chain and m[x] not in chain)
    maps.append({**{x:x for x in fixed},head:m[head],m[head]:m[m[head]],other:m[other]})
    core = component(maps,83)
    assert all(chart[x] < 81 for x in core)
    restricted = [{x:y for x,y in m.items() if x in core} for m in maps]
    return {'seed':seed,'chart':chart,'delta':delta,'maps':maps,'core_maps':restricted,'labels':core}


def main():
    start = time.monotonic()
    controls = []
    for seed in range(701000,701016):
        s = plant(seed)
        fit = analyze(s['core_maps'],s['labels'],27)
        assert fit['status'] == 'NO_PHASE_OBSTRUCTION'
        assert any(tuple(p['delta']) == tuple(s['delta']) for p in fit['survivors'])
        controls.append({'source':s,'fit':fit})
    negatives = []
    rng = random.Random(701)
    for _ in range(16):
        labels = rng.sample(range(68),68)
        maps = [{labels[j]:labels[(j+1)%68] for j in range(68)}]+[{x:x for x in range(68)} for _ in range(3)]
        fit = analyze(maps,list(range(68)),27)
        assert fit['status'] == 'PHASE_CAPACITY_EXCLUDED'
        negatives.append({'maps':maps,'fit':fit})
    tiny = []
    for n in range(2,6):
        for _ in range(8):
            p = rng.sample(range(n),n)
            maps = [{p[j]:p[(j+1)%n] for j in range(n)}]
            for _ in range(3):
                p = rng.sample(range(n),n)
                maps.append({x:p[x] for x in rng.sample(range(n),rng.randrange(1,n+1))})
            fit = analyze(maps,list(range(n)),(n+2)//3)
            tiny.append({'maps':maps,'fit':fit})
    rows = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,rows.values())) == 1036
    raw = [dict(zip(rows[a][s:e],rows[b][t:t+e-s])) for a,s,e,b,t in
           [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]]
    core = component(raw,83)
    maps = [{x:y for x,y in m.items() if x in core} for m in raw]
    actual = analyze(maps,core,27)
    result = {'controls':controls,'negatives':negatives,'tiny':tiny,'actual_maps':maps,'actual':actual,
              'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):hashlib.sha256(p.read_bytes()).hexdigest()
                        for p in (ROOT/'data/corpus.json',HERE/'PLAN.md',HERE/'run.py')}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'status':actual['status'],'rank':actual['rank'],'matrix':[x['coefficients'] for x in actual['loops']],
                      'walk_lengths':[len(x['walk']) for x in actual['loops']],
                      'rejections':dict(Counter(x['reason'] for x in actual['decisions'])),'seconds':result['seconds']}))


if __name__ == '__main__':
    main()
