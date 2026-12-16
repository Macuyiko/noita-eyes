from collections import defaultdict, deque
import hashlib
import itertools
import json
from pathlib import Path
import random
import time
import rotation_helper

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def eliminate(n,g,edges):
    graph = [[] for _ in range(n)]
    for a,b,rhs in edges:
        graph[a].append((b,rhs))
        graph[b].append((a,[(-v)%3 for v in rhs]))
    potential = [None]*n; roots = 0
    for root in range(n):
        if potential[root] is not None:
            continue
        roots += 1; potential[root] = [0]*(g+1); queue = deque([root])
        while queue:
            a = queue.popleft()
            for b,rhs in graph[a]:
                if potential[b] is None:
                    potential[b] = [(x+y)%3 for x,y in zip(potential[a],rhs)]
                    queue.append(b)
    equations = [[(x-y-z)%3 for x,y,z in zip(potential[b],potential[a],rhs)] for a,b,rhs in edges]
    return equations,potential,roots


def solve_binary(equations,g):
    rows = sorted(set(tuple(row) for row in equations if any(row)))
    columns = [tuple(row[j+1] for row in rows) for j in range(g)]
    target = tuple((-row[0])%3 for row in rows)
    split = g//2
    def sums(cols):
        values = [(0,)*len(rows)]
        for col in cols:
            values += [tuple((x+y)%3 for x,y in zip(v,col)) for v in values]
        return values
    left = defaultdict(lambda:[0,None])
    for mask,v in enumerate(sums(columns[:split])):
        left[v][0] += 1
        if left[v][1] is None:
            left[v][1] = mask
    count = 0; example = None
    for mask,v in enumerate(sums(columns[split:])):
        wanted = tuple((x-y)%3 for x,y in zip(target,v))
        if wanted in left:
            multiplicity,first = left[wanted]
            count += multiplicity
            if example is None:
                full = first+(mask<<split)
                example = [(full>>j)&1 for j in range(g)]
    return {'count':count,'bits':example,'equations':rows,
            'subset_vectors':(1<<split)+(1<<(g-split))}


def face_case(panels,blocks,actions):
    n = len(blocks)-1
    classes = {x:j for j,block in enumerate(blocks) for x in block}
    maps = []
    for a,s,e,b,t in WINDOWS:
        pairs = list(zip(panels[a][s:e],panels[b][t:t+e-s]))
        m = dict(pairs)
        assert all(m[x] == y for x,y in pairs) and len(set(m.values())) == len(m)
        maps.append(m)
    diagnostic = rotation_helper.analyze(blocks,maps,actions)
    assert diagnostic['status'] == 'ROTATION_COMPATIBLE'
    graph = [[] for _ in range(n)]
    for edge in diagnostic['constraints']:
        a,b,p = edge['source'],edge['target'],edge['parity']
        graph[a].append((b,p)); graph[b].append((a,p))
    group = [None]*n; parity = [None]*n; g = 0
    for root in range(n):
        if group[root] is not None:
            continue
        group[root],parity[root] = g,0; queue = deque([root]); g += 1
        while queue:
            a = queue.popleft()
            for b,p in graph[a]:
                if group[b] is None:
                    group[b],parity[b] = group[a],parity[a]^p; queue.append(b)
                assert group[b] == group[a] and parity[b] == parity[a]^p
    faces = {}
    for b,block in enumerate(blocks[:-1]):
        for i,x in enumerate(sorted(block)):
            coeff = (0,1,-1)[i]
            expression = [0]*(g+1)
            expression[0] = (i+coeff*parity[b])%3
            expression[1+group[b]] = (coeff*(1-2*parity[b]))%3
            faces[x] = expression
    row = panels['E2']; counts = []; current = [0]*n
    for t,x in enumerate(row):
        counts.append(current[:])
        if t >= 1 and classes[x] < n:
            current[classes[x]] += 1
    edges = []
    for t,u in zip(range(40,71),range(75,106)):
        x,y = row[t],row[u]; a,b = classes[x],classes[y]
        if a == n or b == n:
            assert a == b == n and x == y
            continue
        rhs = [(v-w)%3 for v,w in zip(faces[y],faces[x])]
        rhs[0] = (rhs[0]+counts[t][a]-counts[u][b])%3
        edges.append([a,b,rhs])
    equations,potential,phase_components = eliminate(n,g,edges)
    solution = solve_binary(equations,g)
    phases = signs = None
    if solution['count']:
        bits = solution['bits']
        phases = [(p[0]+sum(c*z for c,z in zip(p[1:],bits)))%3 for p in potential]
        signs = [parity[b]^bits[group[b]] for b in range(n)]
        face_values = {x:(e[0]+sum(c*z for c,z in zip(e[1:],bits)))%3 for x,e in faces.items()}
        for t,u in zip(range(40,71),range(75,106)):
            x,y = row[t],row[u]; a,b = classes[x],classes[y]
            if a < n:
                assert (face_values[x]-phases[a]-counts[t][a])%3 == (face_values[y]-phases[b]-counts[u][b])%3
    return {'status':'FACE_COMPATIBLE' if solution['count'] else 'ALL_ORIENTATIONS_REJECTED',
            'orientation_components':g,'group':group,'parity':parity,
            'phase_components':phase_components,'edges':edges,'potential':potential,
            'solution':solution,'signs':signs,'initial_body_phases':phases,
            'raw_maps':maps,'blocks':blocks,'actions':actions}


def tiny():
    rng = random.Random(711); cases = []
    for n in (2,3,4,5):
        for repetition in range(4):
            bits = [rng.randrange(2) for _ in range(n)]
            alpha = [rng.randrange(3) for _ in range(n)]
            edges = []
            for _ in range(2*n):
                a,b = rng.randrange(n),rng.randrange(n)
                coeff = [rng.randrange(3) for _ in range(n)]
                constant = (alpha[b]-alpha[a]-sum(c*z for c,z in zip(coeff,bits)))%3
                edges.append([a,b,[constant,*coeff]])
            for negative in (False,True):
                candidate = edges+([[0,0,[1]+[0]*n]] if negative else [])
                equations,potential,roots = eliminate(n,n,candidate)
                solved = solve_binary(equations,n)
                expected = 0
                for z in itertools.product((0,1),repeat=n):
                    rhs = [(e[2][0]+sum(c*b for c,b in zip(e[2][1:],z)))%3 for e in candidate]
                    expected += any(all((p[b]-p[a])%3 == r for (a,b,_),r in zip(candidate,rhs))
                                    for p in itertools.product(range(3),repeat=n))
                assert solved['count'] == expected and bool(expected) != negative
                cases.append({'n':n,'edges':candidate,'solution':solved,'expected':expected})
    return cases


def main():
    start = time.monotonic(); calibration = tiny()
    sources = json.loads((ROOT/'experiments/bidirectional_rank/sources.json').read_text())
    cases = []; paths = [ROOT/'data/corpus.json',ROOT/'experiments/bidirectional_rank/sources.json',HERE/'PLAN.md',HERE/'run.py',HERE/'rotation_helper.py']
    for s in sources:
        classes = {x:j for j,block in enumerate(s['blocks']) for x in block}
        actions = [[classes[p[block[0]]] for block in s['blocks']] for p in s['relative_actions']]
        result = face_case(s['panels'],s['blocks'],actions)
        bits = [None]*result['orientation_components']
        for b,block in enumerate(s['blocks'][:-1]):
            order = [s['chart'][3*b+k] for k in range(3)]
            first = min(block); following = order[(order.index(first)+1)%3]
            sign = int(following == sorted(block)[2])
            bit = sign^result['parity'][b]; g = result['group'][b]
            assert bits[g] in (None,bit); bits[g] = bit
        assert all((e[0]+sum(c*z for c,z in zip(e[1:],bits)))%3 == 0 for e in result['solution']['equations'])
        assert result['solution']['count'] > 0
        cases.append({'name':f'truth_{s["seed"]}','panels':s['panels'],'result':result,'true_bits':bits})
    for folder in ('rank_recurrence','bidirectional_rank'):
        p = ROOT/f'experiments/{folder}/result.json'; paths.append(p)
        old = json.loads(p.read_text()); fit = old['controls'][0]['trace'][-1]['fit']
        result = face_case(sources[0]['panels'],fit['blocks'],fit['block_actions'])
        cases.append({'name':folder+'_source0_fit','panels':sources[0]['panels'],'frozen_key_sha256':fit['witness_sha256'],'result':result})
    p = ROOT/'experiments/joint_card_entry/result.json'; paths.append(p)
    fit = json.loads(p.read_text())['actual']['trace'][-1]['fit']
    panels = json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert sum(map(len,panels.values())) == 1036
    cases.append({'name':'actual_N706_frozen','panels':panels,'frozen_key_sha256':fit['witness_sha256'],
                  'result':face_case(panels,fit['blocks'],fit['block_actions'])})
    result = {'calibration':calibration,'cases':cases,'seconds':time.monotonic()-start,
              'hashes':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in paths}}
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({'tiny':len(calibration),'cases':[{'name':c['name'],'status':c['result']['status'],
          'free_bits':c['result']['orientation_components'],'surviving_orientations':c['result']['solution']['count']} for c in cases],
          'seconds':result['seconds']}))


if __name__ == '__main__':
    main()
