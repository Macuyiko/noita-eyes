import hashlib
import itertools
import json
import random
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
SOURCE = HERE.parent/"suffix_ring_jump/sources.json"
POLICY = HERE.parent/"suffix_ring_all_inside/result.json"


def read(path):
    return json.loads(path.read_bytes())


def digest(data):
    return hashlib.sha256(data).hexdigest()


def add(a,b,scale=1):
    out = dict(a)
    for c,value in b.items():
        updated = out.get(c,0)+scale*value
        if updated:
            out[c] = updated
        elif c in out:
            del out[c]
    return out


class Elimination:
    def __init__(self, prime):
        self.prime = prime
        self.rows = {}
        self.inconsistent = False

    def reduce(self, coeffs, rhs):
        p = self.prime
        reduced = {x:a%p for x,a in coeffs.items() if a%p}
        for x in self.rows:
            if x not in reduced:
                continue
            row,value = self.rows[x]
            factor = -reduced[x]
            reduced = {k:a%p for k,a in add(reduced,row,factor).items() if a%p}
            rhs += factor*value
        return reduced,rhs%p

    def impose(self, coeffs, rhs):
        row,rhs = self.reduce(coeffs,rhs)
        if not row:
            self.inconsistent |= rhs!=0
            return False
        pivot = min(row)
        inv = pow(row[pivot],-1,self.prime)
        self.rows[pivot] = ({x:a*inv%self.prime for x,a in row.items()},rhs*inv%self.prime)
        return True

    def fixed(self, coeffs):
        remainder,rhs = self.reduce(coeffs,0)
        return (-rhs)%self.prime if not remainder else None


def preflight():
    rng = random.Random(941)
    cases = 0
    for p in (2,3,5):
        for _ in range(36):
            sampled = [rng.randrange(p) for _ in range(4)]
            equations = [{i:rng.randrange(p) for i in range(4)} for _ in range(rng.randrange(6))]
            rhs = [sum(a*sampled[i] for i,a in row.items())%p for row in equations]
            if rhs and rng.randrange(2):
                rhs[-1] = (rhs[-1]+1)%p
            elimination = Elimination(p)
            for row,w in zip(equations,rhs,strict=True):
                elimination.impose(row,w)
            literal = [x for x in itertools.product(range(p),repeat=4)
                       if all(sum(a*x[i] for i,a in row.items())%p==w for row,w in zip(equations,rhs,strict=True))]
            assert bool(literal) != elimination.inconsistent
            if literal:
                for _ in range(8):
                    row = {i:rng.randrange(p) for i in range(4)}
                    values = {sum(a*x[i] for i,a in row.items())%p for x in literal}
                    assert elimination.fixed(row)==(next(iter(values)) if len(values)==1 else None)
            cases += 1
    return cases


def graph(rows, ties):
    words = {(p,t):tuple(row[t-2:t+1]) for p,row in rows.items() for t in range(3,len(row))}
    keys = sorted(set(words.values()))
    key_id = {key:i for i,key in enumerate(keys)}
    parent = list(range(len(keys)))

    def find(i):
        while parent[i]!=i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for tie in ties:
        a,b = (key_id[words[tuple(cell)]] for cell in tie["cells"])
        parent[find(a)] = find(b)
    labels = {key:find(i) for key,i in key_id.items()}
    edges = defaultdict(list)
    for (a,b,c),i in labels.items():
        assert a!=b and b!=c
        edges[b].append((a,c,i))
    cycles,inequalities = [],[]
    summaries = []
    for b, triples in sorted(edges.items()):
        adj = defaultdict(list)
        for k,(a,c,i) in enumerate(triples):
            adj[a].append((c,i,1,k))
            adj[c].append((a,i,-1,k))
        positions,tree = {},set()
        components = []
        for start in sorted(adj):
            if start in positions:
                continue
            positions[start] = {}
            stack = [start]
            component = [start]
            while stack:
                a = stack.pop()
                for c,i,d,k in adj[a]:
                    if c in positions:
                        continue
                    tree.add(k)
                    positions[c] = add(positions[a],{i:d})
                    component.append(c)
                    stack.append(c)
            components.append(component)
            for x,y in itertools.combinations(sorted(component),2):
                inequalities.append((b,x,y,add(positions[y],positions[x],-1)))
        for k,(a,c,i) in enumerate(triples):
            if k not in tree:
                cycles.append((b,a,c,add(add(positions[c],positions[a],-1),{i:-1})))
        summaries.append([b,len(triples),len(adj),len(components),len(triples)-len(tree)])
    return words,labels,cycles,inequalities,summaries


def physical(ring, words, labels, cycles, inequalities):
    values = {}
    for a,b,c in set(words.values()):
        reduced = [x for x in ring if x!=b]
        jump = (reduced.index(c)-reduced.index(a))%82
        i = labels[a,b,c]
        assert values.setdefault(i,jump)==jump
    for b,a,c,row in cycles:
        assert sum(values[i]*w for i,w in row.items())%82==0
    for b,a,c,row in inequalities:
        reduced = [x for x in ring if x!=b]
        assert sum(values[i]*w for i,w in row.items())%82==(reduced.index(c)-reduced.index(a))%82!=0
    return values


def analyze(rows,ties,ring):
    words,labels,cycles,ineq,summaries = graph(rows,ties)
    assert len(words)==1009
    expected = physical(ring,words,labels,cycles,ineq) if ring else None
    e2,e41 = Elimination(2),Elimination(41)
    for _,_,_,row in cycles:
        e2.impose(row,0)
        e41.impose(row,0)
    ranks = [len(e2.rows),len(e41.rows)]
    derived = []
    for b,a,c,row in ineq:
        if e41.fixed(row)==0 and e2.impose(row,1):
            derived.append([b,a,c])
            if expected:
                assert sum(expected[i]*w for i,w in row.items())%82==41
    fixed,forced_nonzero = {},[]
    if not e2.inconsistent:
        for word,i in sorted(labels.items()):
            x,y = e2.fixed({i:1}),e41.fixed({i:1})
            if x is None or y is None:
                continue
            jump = y if y%2==x else y+41
            fixed[i] = jump
            if expected:
                assert expected[i]==jump
            if jump:
                forced_nonzero.append(dict(triple=word,jump=jump,cells=[cell for cell,w in words.items() if w==word]))
    return dict(classes=len(set(labels.values())),triples=len(labels),cycles=len(cycles),
        cycles_nontrivial=sum(bool(r) for *_,r in cycles),inequalities=len(ineq),
        ranks=ranks,additional_binary_constraints=derived,inconsistent=e2.inconsistent or e41.inconsistent,
        forced_jump_classes=len(fixed),forced_jump_cells=sum(labels[w] in fixed for w in words.values()),
        forced_nonzero=forced_nonzero,summaries=summaries,
        projection_hash=digest(json.dumps([cycles,ineq],sort_keys=True).encode()))


def main():
    target = HERE/"result.json"
    assert not target.exists()
    tests = preflight()
    plants = read(SOURCE)
    loc = read(POLICY)["retained"]
    rows = [p["rows"] for p in plants] + [read(CORPUS)["full"]]
    keys = [p["ring"] for p in plants]+[None]
    assert all(sum(map(len,r.values()))==1036 for r in rows)
    assert [sum(e["policy"]==k for e in loc) for k in range(3)]==[30,31,32]
    result = []
    for i,(r,k) in enumerate(zip(rows,keys,strict=True)):
        result.append([analyze(r,l,k) for l in ([],loc)])
        print(i,[(c["cycles"],c["ranks"],c["forced_jump_classes"],
                  len(c["forced_nonzero"]),c["inconsistent"]) for c in result[-1]],flush=True)
    paths = [CORPUS,SOURCE,POLICY,Path(__file__).resolve(),HERE/"PLAN.md"]
    out = dict(controls_checked=2,small_systems=tests,cases=result,
        hashes={p.relative_to(ROOT).as_posix():digest(p.read_bytes()) for p in paths},
        key_hashes=[digest(bytes(k)) for k in keys if k])
    target.write_text(json.dumps(out,indent=2)+"\n",encoding="ascii")


if __name__ == "__main__":
    main()
