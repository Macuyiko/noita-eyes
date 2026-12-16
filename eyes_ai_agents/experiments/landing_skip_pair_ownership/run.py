import itertools
import json
import random
import runpy
import time
from collections import defaultdict
from pathlib import Path

from pysat.solvers import Solver


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
POLICY = HERE.parent / "suffix_ring_all_inside/result.json"
PREVIOUS = HERE.parent / "landing_skip_short_cycles/run.py"
P = 83
short = runpy.run_path(str(PREVIOUS))
read, sha, verify_book, emit, cycle_length, possibilities, literal_data = (
    short[k] for k in ("read","sha","verify_book","emit","cycle_length","possibilities","literal_data")
)


class Partition:
    def __init__(self, labels):
        self.parent = {a:a for a in labels}

    def find(self,a):
        while self.parent[a]!=a:
            self.parent[a] = self.parent[self.parent[a]]
            a = self.parent[a]
        return a

    def merge(self,a,b):
        self.parent[self.find(b)] = self.find(a)


def pairing_family(k):
    points = list(itertools.product(range(3),repeat=4))
    indexed = {p:i for i,p in enumerate(points)}
    directions = [p for p in points if next((x for x in p if x),0)==1][:k]
    options = []
    for d in directions:
        per_dir = set()
        for p in points:
            line = tuple(sorted(indexed[tuple((a+scalar*b)%3 for a,b in zip(p,d))]
                                for scalar in range(3)))
            per_dir.add(line)
        assert len(per_dir)==27
        options.append(sorted(per_dir))
    variants = [[(t,z) for t in lines for z in t] for lines in options]
    by_extra = [[[] for _ in points] for _ in range(2)]
    width = 81
    with Solver(name="minicard") as solver:
        for i,group in enumerate(variants):
            variables = list(range(i*width+1,(i+1)*width+1))
            solver.add_clause(variables)
            solver.add_atmost(variables,1)
            for var,(triangle,z) in zip(variables,group,strict=True):
                by_extra[1][z].append(var)
                for x in triangle:
                    if x!=z:
                        by_extra[0][x].append(var)
        for side in by_extra:
            for group in side:
                solver.add_atmost(group,1)
        cutoff = time.monotonic()+10
        answer = None
        while answer is None and time.monotonic()<cutoff:
            solver.conf_budget(5000)
            answer = solver.solve_limited()
        assert answer is True
        model = set(solver.get_model())
    selected = [next(variant for j,variant in enumerate(group,i*width+1) if j in model)
                for i,group in enumerate(variants)]
    return options, selected


def positive(template,ties,k):
    available, chosen = pairing_family(k)
    rng = random.Random(968000+k)
    labels = list(range(P))
    rng.shuffle(labels)
    maps = []
    for lines,(replace,z) in zip(available,chosen,strict=True):
        triangles = [line for line in lines if line!=replace]
        triangles.append(tuple(sorted([81,*[x for x in replace if x!=z]])))
        cycles = [*triangles,(z,82)]
        perm = [None]*P
        for cycle in cycles:
            for a,b in zip(cycle,cycle[1:]+cycle[:1]):
                perm[labels[a]] = labels[b]
        maps.append(perm)
    assert all(sum(cycle_length(p,a)==2 for a in range(P))==2 for p in maps)
    assert all(cycle_length(p,a) in (2,3) for p in maps for a in range(P))
    owner = {}
    for code,perm in enumerate(maps):
        for a,b in enumerate(perm):
            pair = tuple(sorted((a,b)))
            assert owner.setdefault(pair,code)==code
    lookup = verify_book(maps)
    cells = list(literal_data(template))
    policy = Partition(cells)
    for t in ties:
        a,b = map(tuple,t["cells"])
        policy.merge(a,b)
    drawings = {root:rng.randrange(k) for root in sorted({policy.find(x) for x in cells})}
    codes = [drawings[policy.find(cell)] for cell in cells]
    rows = {name:row[:3] for name,row in template.items()}
    for (panel,_),code in zip(cells,codes,strict=True):
        a,b = rows[panel][-2:]
        q = emit(maps[code],a,b)
        assert lookup[a,b,q]==code
        rows[panel].append(q)
    assert len(set(codes))==k
    return dict(rows=rows,codes=codes,maps=maps,choices=chosen,labels=labels,
                known_book_sha256=sha(bytes(x for p in maps for x in p)),
                known_input_sha256=sha(bytes(codes)))


def analyze(data,ties):
    def key(t):
        a,b,c = t
        return (min(a,c),max(a,c)) if a!=c else t

    pairs = {cell:key(t) for cell,t in data.items()}
    partition = Partition(pairs.values())
    for tie in ties:
        a,b = map(tuple,tie["cells"])
        partition.merge(pairs[a],pairs[b])
    groups = defaultdict(list)
    for cell,pair in pairs.items():
        groups[partition.find(pair)].append(cell)
    largest = 0
    largest_graph = 0
    for cells in groups.values():
        triples = sorted({data[c] for c in cells})
        largest = max(largest,len(triples))
        vertices = {x for a,b,c in triples if a!=c for x in (a,c)}
        labels = Partition(vertices)
        for a,b,c in triples:
            if a!=c:
                labels.merge(a,c)
        graph = defaultdict(list)
        for x in sorted(vertices):
            graph[labels.find(x)].append(x)
        longest = max(graph.values(),key=len,default=[])
        largest_graph = max(largest_graph,len(longest))
        if len(longest)>3:
            return dict(status="FOUR_CONNECTED",cells=cells,labels=longest,
                        groups=len(groups),largest_graph=largest_graph)
        if not possibilities(triples,[],P):
            return dict(status="NO_SINGLE_CODE",cells=cells,triples=triples,
                        groups=len(groups),largest_graph=largest_graph)
    return dict(status="LOCAL_PASS",groups=len(groups),largest=largest,largest_graph=largest_graph)


def small():
    tested = 0
    n = 5
    states = list(itertools.permutations(range(n),2))
    perms = [p for p in itertools.permutations(range(n))
             if all(cycle_length(p,a)<=3 for a in range(n))]
    out = {p:tuple(emit(p,a,b) for a,b in states) for p in perms}
    pairs = {p:{tuple(sorted((a,b))) for a,b in enumerate(p) if a!=b} for p in perms}
    for u,v in itertools.combinations(perms,2):
        if all(a!=b for a,b in zip(out[u],out[v],strict=True)):
            assert pairs[u].isdisjoint(pairs[v])
            tested += 1
    return tested


def selected(ties,mask):
    return [t for t in ties if mask & (1 << t["policy"])]


def core(data,ties):
    reduced = ties.copy()
    for tie in ties:
        rest = [t for t in reduced if t is not tie]
        if analyze(data,rest)["status"]!="LOCAL_PASS":
            reduced = rest
    outcome = analyze(data,reduced)
    assert outcome["status"]!="LOCAL_PASS"
    assert all(analyze(data,[t for t in reduced if t is not drop])["status"]=="LOCAL_PASS"
               for drop in reduced)
    return dict(ties=reduced,**outcome)


def main():
    template = read(CORPUS)["full"]
    ties = read(POLICY)["retained"]
    assert len(ties)==93
    preflight = small()
    results = []
    for k in (17,37,0):
        plant = positive(template,ties,k) if k else None
        data = literal_data(plant["rows"] if plant else template)
        assert len(data)==1009
        cases = []
        for mask in range(8):
            trial = selected(ties,mask)
            answer = analyze(data,trial)
            if plant:
                assert answer["status"]=="LOCAL_PASS"
            if answer["status"]!="LOCAL_PASS":
                answer["core"] = core(data,trial)
            print(k,mask,answer["status"],len(answer.get("core",{}).get("ties",[])),flush=True)
            cases.append(dict(mask=mask,ties=len(trial),**answer))
        results.append(dict(k=k,plant=plant,results=cases))
    paths = (CORPUS,POLICY,PREVIOUS,HERE/"PLAN.md",Path(__file__))
    with (HERE/"result.json").open("x",encoding="utf-8") as out:
        json.dump(dict(cases=results,preflight=preflight,
                       hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in paths}),
                  out,separators=(",",":"))


if __name__=="__main__":
    main()
