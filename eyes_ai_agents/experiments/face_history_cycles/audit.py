from collections import Counter, deque
import hashlib
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
WINDOWS = [('E2',40,71,'E2',75),('E4',58,90,'E5',59),('E4',69,102,'W4',72),('E1',34,50,'W1',34)]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def reduce_rows(rows,columns):
    rows = [row[:] for row in rows]; pivot = 0; pivots = []
    for col in columns:
        k = next((k for k in range(pivot,len(rows)) if rows[k][col]%3),None)
        if k is None:
            continue
        rows[pivot],rows[k] = rows[k],rows[pivot]
        inverse = rows[pivot][col]%3
        rows[pivot] = [(x*inverse)%3 for x in rows[pivot]]
        for k,row in enumerate(rows):
            if k != pivot and row[col]:
                factor = row[col]
                rows[k] = [(x-factor*y)%3 for x,y in zip(row,rows[pivot])]
        pivots.append(col); pivot += 1
    return rows,pivots


def count_signs(n,g,edges):
    rows = []
    for a,b,rhs in edges:
        row = [0]*(n+g+1)
        row[a] -= 1; row[b] += 1
        row[n:n+g] = [-v for v in rhs[1:]]
        row[-1] = rhs[0]
        rows.append([v%3 for v in row])
    reduced,_ = reduce_rows(rows,range(n))
    projected = [r[n:] for r in reduced if not any(r[:n])]
    rr,pivots = reduce_rows(projected,range(g))
    if any(not any(row[:-1]) and row[-1] for row in rr):
        return 0
    independent = rr[:len(pivots)]
    free = [j for j in range(g) if j not in pivots]
    groups = Counter(tuple(row[j] for row in independent) for j in free)
    zero = groups.pop((0,)*len(pivots),0)
    items = list(groups.items()); total = 0
    # Equal coefficient columns can be summed by how many binary ones they
    # contain. Binomial weights count every original binary assignment.
    for multiplicities in itertools.product(*(range(size+1) for col,size in items)):
        rhs = [row[-1] for row in independent]; weight = 1
        for k,(col,size) in zip(multiplicities,items):
            rhs = [(x-k*y)%3 for x,y in zip(rhs,col)]
            weight *= math.comb(size,k)
        if all(x in (0,1) for x in rhs):
            total += weight
    return total*(1<<zero)


def index_face(block,x,sign):
    order = sorted(block)
    if sign:
        order[1],order[2] = order[2],order[1]
    return order.index(x)


def check_case(case):
    r = case['result']; blocks = r['blocks']; n = len(blocks)-1
    classes = {x:b for b,block in enumerate(blocks) for x in block}
    assert sorted(classes) == list(range(83)) and list(map(len,blocks)) == [3]*27+[2]
    maps = []
    for a,s,e,b,t in WINDOWS:
        pairs = list(zip(case['panels'][a][s:e],case['panels'][b][t:t+e-s]))
        m = dict(pairs)
        assert len(set(m.values())) == len(m) and all(m[x] == y for x,y in pairs)
        maps.append(m)
    assert maps == [{int(x):y for x,y in m.items()} for m in r['raw_maps']]
    parity_edges = []
    for m,q in zip(maps,r['actions'],strict=True):
        assert sorted(q[:-1]) == list(range(n)) and q[-1] == n
        assert all(classes[y] == q[classes[x]] for x,y in m.items())
        for b,block in enumerate(blocks[:-1]):
            known = [(x,y) for x,y in m.items() if x in block]
            if len(known) < 2:
                continue
            target = q[b]
            possible = [(s,t) for s,t in itertools.product((0,1),repeat=2)
                        if len({(index_face(blocks[target],y,t)-index_face(block,x,s))%3 for x,y in known}) == 1]
            parity = possible[0][0]^possible[0][1]
            assert possible == [(s,t) for s,t in itertools.product((0,1),repeat=2) if s^t == parity]
            parity_edges.append((b,target,parity))
    groups = [None]*n; parity = [None]*n; g = 0
    for root in range(n):
        if groups[root] is not None:
            continue
        groups[root],parity[root] = g,0; g += 1; queue = deque([root])
        while queue:
            a = queue.popleft()
            for u,v,p in parity_edges:
                if a not in (u,v):
                    continue
                b = v if a == u else u
                if groups[b] is None:
                    groups[b],parity[b] = groups[a],parity[a]^p; queue.append(b)
                assert groups[b] == groups[a] and parity[b] == parity[a]^p
    assert (groups,parity,g) == (r['group'],r['parity'],r['orientation_components'])
    def expression(x):
        b = classes[x]; base = index_face(blocks[b],x,parity[b])
        switched = index_face(blocks[b],x,1-parity[b])
        coeff = [0]*g; coeff[groups[b]] = (switched-base)%3
        return [base,*coeff]
    row = case['panels']['E2']; edges = []
    for t,u in zip(range(40,71),range(75,106)):
        x,y = row[t],row[u]; a,b = classes[x],classes[y]
        if a == n or b == n:
            assert a == b == n and x == y
            continue
        fx,fy = expression(x),expression(y)
        rhs = [(v-w)%3 for v,w in zip(fy,fx)]
        rhs[0] = (rhs[0]+sum(classes[z] == a for z in row[1:t])-sum(classes[z] == b for z in row[1:u]))%3
        edges.append([a,b,rhs])
    assert edges == r['edges']
    count = count_signs(n,g,edges)
    assert count == r['solution']['count']
    assert r['status'] == ('FACE_COMPATIBLE' if count else 'ALL_ORIENTATIONS_REJECTED')
    if count:
        bits = r['solution']['bits']
        signs = [parity[b]^bits[groups[b]] for b in range(n)]
        assert signs == r['signs']
        phases = r['initial_body_phases'][:]; offsets = {}
        for t,x in enumerate(row[1:],1):
            b = classes[x]
            if b < n:
                offsets[t] = (index_face(blocks[b],x,signs[b])-phases[b])%3
                phases[b] = (phases[b]+1)%3
        assert all(t not in offsets or offsets[t] == offsets[u] for t,u in zip(range(40,71),range(75,106)))
    if 'true_bits' in case:
        z = case['true_bits']
        alpha = r['potential']
        p = [(v[0]+sum(c*b for c,b in zip(v[1:],z)))%3 for v in alpha]
        assert all((p[b]-p[a]-rhs[0]-sum(c*v for c,v in zip(rhs[1:],z)))%3 == 0 for a,b,rhs in edges)
    return {'name':case['name'],'orientation_bits':g,'surviving':count}


def main():
    result = json.loads((HERE/'result.json').read_text())
    for path,h in result['hashes'].items():
        assert sha(ROOT/path) == h
    for c in result['calibration']:
        n = c['n']; expected = 0
        for bits in itertools.product((0,1),repeat=n):
            rhs = [(e[2][0]+sum(c*z for c,z in zip(e[2][1:],bits)))%3 for e in c['edges']]
            expected += any(all((phase[b]-phase[a])%3 == value for (a,b,_),value in zip(c['edges'],rhs))
                            for phase in itertools.product(range(3),repeat=n))
        assert expected == c['expected'] == c['solution']['count'] == count_signs(n,n,c['edges'])
    sources = json.loads((ROOT/'experiments/bidirectional_rank/sources.json').read_text())
    for s,c in zip(sources,result['cases'][:2],strict=True):
        assert c['name'] == f'truth_{s["seed"]}' and c['panels'] == s['panels'] and c['result']['blocks'] == s['blocks']
    for folder,c in zip(('rank_recurrence','bidirectional_rank'),result['cases'][2:4],strict=True):
        fit = json.loads((ROOT/f'experiments/{folder}/result.json').read_text())['controls'][0]['trace'][-1]['fit']
        assert c['panels'] == sources[0]['panels'] and c['frozen_key_sha256'] == fit['witness_sha256']
        assert c['result']['blocks'] == fit['blocks'] and c['result']['actions'] == fit['block_actions']
    corpus = json.loads((ROOT/'data/corpus.json').read_text())['full']
    c = result['cases'][-1]
    fit = json.loads((ROOT/'experiments/joint_card_entry/result.json').read_text())['actual']['trace'][-1]['fit']
    assert sum(map(len,corpus.values())) == 1036 and c['panels'] == corpus
    assert c['frozen_key_sha256'] == fit['witness_sha256'] and c['result']['blocks'] == fit['blocks'] and c['result']['actions'] == fit['block_actions']
    checked = [check_case(c) for c in result['cases']]
    out = {'status':'PASS','tiny_cases':len(result['calibration']),'cases':checked,
           'result_sha256':sha(HERE/'result.json'),'auditor_sha256':sha(Path(__file__))}
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n'); print(json.dumps(out))


if __name__ == '__main__':
    main()
