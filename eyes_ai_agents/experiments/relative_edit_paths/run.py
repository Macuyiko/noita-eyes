"""Shortest paths with per-edit support between neighbouring partial maps."""
from functools import lru_cache
from hashlib import sha256
import importlib.util
from itertools import permutations
import json
from pathlib import Path
from random import Random

HERE = Path(__file__).resolve().parent
DISTANCE_SOURCE = HERE.parent/'relative_move_bounds'/'run.py'
spec = importlib.util.spec_from_file_location('relative_move_distance', DISTANCE_SOURCE)
distance_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(distance_module)
distance = distance_module.distance

PROFILES = ((83,83),(0,83),(2,83),(4,83),(2,2),(4,4),(8,8))
PAIRS = (('E1','W1'),('E4','W4'))
TYPES = ((1,1),(1,0),(0,1))
BUDGET = 12


class Graph:
    def __init__(self, a, b):
        self.a,self.b = a,b
        self.n,self.m = len(a),len(b)
        self.run_cache = {}
        self.distances = lru_cache(maxsize=200_000)(self.dissimilarity)

    def runs(self,i,j):
        key = i,j
        if key not in self.run_cache:
            available = [({}, {})]
            direct,inverse = {},{}
            for x,y in zip(self.a[i:],self.b[j:]):
                if direct.get(x,y)!=y or inverse.get(y,x)!=x:
                    break
                direct[x], inverse[y] = y,x
                available.append((direct.copy(),inverse.copy()))
            self.run_cache[key] = available
        return self.run_cache[key]

    def dissimilarity(self,a,b):
        return distance(self.runs(*a[:2])[a[2]], self.runs(*b[:2])[b[2]])

    def shortest(self, substitution, indel, budget=BUDGET):
        parents = {}
        frontier = []
        if abs(self.n-self.m)<=budget:
            for k in range(len(self.runs(0,0))):
                state = 0,0,k
                frontier.append(state)
                parents[state] = None
        layers = []
        for depth in range(budget+1):
            layers.append(len(frontier))
            following = []
            for state in frontier:
                i,j,k = state
                used_i,used_j = i+k,j+k
                if (used_i,used_j)==(self.n,self.m):
                    path = [state]
                    while parents[path[-1]] is not None:
                        path.append(parents[path[-1]])
                    return dict(minimum=depth,layers=layers,path=path[::-1])
                if depth==budget:
                    continue
                for x,y in TYPES:
                    I,J = used_i+x,used_j+y
                    if I>self.n or J>self.m or abs((self.n-I)-(self.m-J))>budget-depth-1:
                        continue
                    cap = substitution if x==y else indel
                    for size in reversed(range(len(self.runs(I,J)))):
                        nxt = I,J,size
                        if nxt in parents:
                            continue
                        if cap<83 and k and size and self.distances(state,nxt)>cap:
                            continue
                        parents[nxt] = state
                        following.append(nxt)
            frontier = following
        return dict(minimum=None,lower_bound=budget+1,layers=layers)


def exact_small(a,b,n,sub,indel):
    # Tiny full-permutation trajectory, without independent completions.
    maps = tuple(permutations(range(n)))
    reach = {cap: {p:[q for q in maps if sum(x!=y for x,y in zip(p,q))<=cap] for p in maps}
             for cap in {indel,sub}}
    work = {(0,0):{p:0 for p in maps}}
    for i in range(len(a)+1):
        for j in range(len(b)+1):
            for p,cost in work.get((i,j),{}).items():
                options = []
                if i<len(a) and j<len(b) and p[a[i]]==b[j]:
                    options.append((i+1,j+1,cost,(p,)))
                for x,y in TYPES:
                    if i+x<=len(a) and j+y<=len(b):
                        options.append((i+x,j+y,cost+1,reach[sub if x==y else indel][p]))
                for I,J,new,moves in options:
                    table = work.setdefault((I,J),{})
                    for q in moves:
                        table[q] = min(table.get(q,new),new)
    return min(work[len(a),len(b)].values())


def controls():
    rng = Random(1227001)
    tiny = 0
    strict = 0
    for _ in range(100):
        a,b = [[rng.randrange(3) for _ in range(rng.randrange(2,7))] for _ in range(2)]
        g = Graph(a,b)
        for sub,indel in ((0,0),(0,2),(2,2),(83,83)):
            exact = exact_small(a,b,3,sub,indel)
            observed = g.shortest(sub,indel,len(a)+len(b))['minimum']
            assert observed<=exact
            if sub==indel==83:
                assert observed==exact
            tiny += 1
            strict += observed<exact
    plants = []
    for pattern in ('static','nearby'):
        random = Random(1227002+(pattern=='nearby'))
        perms = []
        alphabet = 37
        for p in range(alphabet):
            swap = list(range(83))
            if pattern=='nearby':
                swap[0],swap[p+1] = swap[p+1],swap[0]
            perms.append(swap)
        base = [random.randrange(alphabet) for _ in range(99)]
        edits = base.copy()
        for idx in (6,18,30,45):
            edits.insert(idx,random.randrange(alphabet))
        for idx in (53,75):
            edits[idx] = (edits[idx]+1)%alphabet
        heads = random.sample(range(83),alphabet)
        records = []
        roots = [random.sample(range(83),83) for _ in range(2)]
        for trace,key in zip((base,edits),roots):
            deck = key
            row = []
            for r in trace:
                row.append(deck[heads[r]])
                deck = [deck[x] for x in perms[r]]
            records.append(row)
        sub, indel = (0,0) if pattern=='static' else (4,4)
        result = Graph(*records).shortest(sub,indel,6)
        assert result['minimum'] is not None and result['minimum']<=6
        plants.append(dict(pattern=pattern,result=result,rows=records,
                  key_sha256=sha256(json.dumps((perms,heads,roots)).encode()).hexdigest(),
                  words_sha256=sha256(json.dumps((base,edits)).encode()).hexdigest(),
                  physical=dict(perms=perms,heads=heads,roots=roots,words=[base,edits])))
    return dict(tiny=tiny,strict_relaxations=strict,plants=plants)


def main():
    data = (HERE.parent.parent/'data'/'corpus.json').read_bytes()
    corpus = json.loads(data)
    assert len(corpus['full'])==9 and sum(map(len,corpus['full'].values()))==1036
    check = controls()
    print('control',check['tiny'],[r['result']['minimum'] for r in check['plants']],flush=True)
    trials = []
    rename = Random(1227007).sample(range(83),83)
    for pair in PAIRS:
        for offset in (0,1):
            a,b = [corpus['full'][n][offset:] for n in pair]
            target, control = Graph(a,b),Graph([rename[x] for x in a],[rename[x] for x in b])
            for sub,indel in PROFILES:
                fit = target.shortest(sub,indel)
                assert fit==control.shortest(sub,indel)
                if pair==PAIRS[0] and sub==indel==83:
                    assert fit['minimum']==6
                trials.append(dict(pair=pair,offset=offset,sub=sub,indel=indel,
                                   lengths=[len(a),len(b)],**fit))
                print(pair,offset,(sub,indel),fit.get('minimum'),sum(fit['layers']),flush=True)
    out = dict(corpus_sha256=sha256(data).hexdigest(),code_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
               distance_source_sha256=sha256(DISTANCE_SOURCE.read_bytes()).hexdigest(),
               budget=BUDGET,calibration=check,trials=trials)
    (HERE/'result.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()
