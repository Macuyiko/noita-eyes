"""Bound every optimal path, grouping rejected continuations by prefix."""
from collections import defaultdict
from hashlib import sha256
import importlib.util
import json
from math import gcd
from pathlib import Path
from random import Random
from time import monotonic

HERE = Path(__file__).resolve().parent
SRC = HERE.parent/'independent_head_edits'/'run.py'
spec = importlib.util.spec_from_file_location('unbounded_edit_source', SRC)
unbounded = importlib.util.module_from_spec(spec)
spec.loader.exec_module(unbounded)


def clock_flags(edges, n):
    graph = defaultdict(set)
    for a,b,d in edges:
        graph[0,a].add(((1,b),d))
        graph[1,b].add(((0,a),-d))
    unexplored = set(graph)
    prime_cycle = True
    while unexplored:
        marker = unexplored.pop()
        position = {marker:0}
        pending = [marker]
        span = 0
        while pending:
            u = pending.pop()
            for v,d in graph[u]:
                x = position[u]+d
                if v in position:
                    span = gcd(span,abs(x-position[v]))
                else:
                    position[v] = x
                    pending.append(v)
                    unexplored.discard(v)
        coords = [[],[]]
        for (side,_),x in position.items():
            coords[side].append(x)
        if any(len(s)!=len(set(s)) for s in coords):
            return False,False

        def possible(order):
            return span%order == 0 and all(len({x%order for x in s})==len(s) for s in coords)

        if possible(n):
            continue
        prime_cycle = False
        if not any(possible(order) for order in range(max(map(len,coords)),n)):
            return False,False
    return True,prime_cycle


def certificate(a,b):
    info = unbounded.bounds(a,b)
    n,m = len(a),len(b)
    potential, valid = info['distance'], info['lengths']
    completion = [[0]*(m+1) for _ in range(n+1)]
    successors = {}
    for i in range(n,-1,-1):
        for j in range(m,-1,-1):
            d = potential[i][j]
            if not d:
                completion[i][j] = 1
                continue
            used = []
            for k in range(valid[i][j]+1):
                choices = []
                for dx,dy in ((1,1),(1,0),(0,1)):
                    I,J = i+k+dx,j+k+dy
                    if I<=n and J<=m and potential[I][J]==d-1:
                        choices.append((I,J))
                if choices:
                    completion[i][j] += sum(completion[I][J] for I,J in choices)
                    used.append((k,choices))
            successors[i,j] = used
    nodes = count = any_clock = full_cycle = 0
    prunes = defaultdict(int)
    finish = monotonic()+120
    readings = []

    def visit(i,j):
        nonlocal nodes,count,any_clock,full_cycle
        if nodes>=750_000 or (nodes&255)==0 and monotonic()>=finish:
            return True
        nodes += 1
        if potential[i][j]==0:
            combined = readings+[(a[i+t],b[j+t],j-i) for t in range(n-i)]
            good, prime = clock_flags(combined,83)
            count += 1
            any_clock += good
            full_cycle += prime
            return False
        start = len(readings)
        for width, children in successors[i,j]:
            readings.extend((a[i+t],b[j+t],j-i) for t in range(len(readings)-start,width))
            if not clock_flags(readings,83)[0]:
                # The later widths include this entire inconsistent prefix.
                suffix = sum(completion[I][J] for k, opts in successors[i,j]
                             if k>=width for I,J in opts)
                count += suffix
                prunes[potential[i][j]] += suffix
                break
            for I,J in children:
                if visit(I,J):
                    return True
        del readings[start:]
        return False

    capped = visit(0,0)
    assert count<=completion[0][0]
    assert capped or count==completion[0][0]
    return dict(minimum=potential[0][0],total_paths=completion[0][0],covered=count,
                arbitrary_survivors=any_clock,cycle_survivors=full_cycle,prefix_nodes=nodes,
                prefix_prunes=prunes,capped=capped)


def test_clock():
    rng = Random(1227049)
    for size in (4,5,7):
        for _ in range(50):
            f = rng.sample(range(size),size)
            g = rng.sample(range(size),size)
            coords = []
            for _ in range(40):
                x, d = rng.randrange(size),rng.randrange(7)
                y = f[x]
                for _ in range(d):
                    y = g[y]
                coords.append((x,y,d))
            assert clock_flags(coords,size)[0]
            clock = [(x,(f[x]+d)%size,d) for x,_,d in coords]
            assert clock_flags(clock,size)==(True,True)
    assert clock_flags([(0,0,0),(0,1,0)],5)==(False,False)
    assert clock_flags([(0,0,0),(0,0,2),(0,1,1)],5)==(True,False)
    return 300


def main():
    source = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    data = json.loads(source)['full']
    assert sum(map(len,data.values())) == 1036
    checked = test_clock()
    trials = []
    for first,second in (('E1','W1'),('E4','W4')):
        for start in (0,1):
            result = certificate(data[first][start:],data[second][start:])
            print(first,second,start,result,flush=True)
            trials.append(dict(pair=[first,second],offset=start,**result))
    rec = dict(corpus_sha256=sha256(source).hexdigest(),
               code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
               suffix_source_sha256=sha256(SRC.read_bytes()).hexdigest(),
               control_checks=checked,trials=trials)
    (HERE/'proof.json').write_text(json.dumps(rec,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
