import hashlib
import itertools
import json
import random
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
POLICY = HERE.parent / "suffix_ring_all_inside/result.json"
P = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def emit(perm,a,b):
    return perm[b] if perm[a]==b else perm[a]


def cycle_length(perm,a):
    b,length = perm[a],1
    while b!=a:
        b = perm[b]
        length += 1
    return length


def verify_book(maps):
    n = len(maps[0])
    assert all(sorted(p)==list(range(n)) for p in maps)
    reverse = [{b:a for a,b in enumerate(p)} for p in maps]
    values = {}
    for a,b in itertools.permutations(range(n),2):
        outputs = [emit(p,a,b) for p in maps]
        assert len(set(outputs))==len(maps) and b not in outputs
        for i,c in enumerate(outputs):
            inv = reverse[i]
            assert emit(inv,c,b)==a
            values[a,b,c] = i
    return values


def construct(template,ties,k):
    rng = random.Random(967000+k)
    old_labels = list(range(1,84))
    relabel = list(range(P))
    rng.shuffle(relabel)
    name = dict(zip(old_labels,relabel,strict=True))
    parts = [None]*P
    for old,new in name.items():
        parts[new] = old//28
    shifts = [(u,u+(u>=14)) for u in range(27)][:k]
    assert all(len(set(values))==k for values in (
        [u for u,v in shifts],[v for u,v in shifts],[(u+v)%28 for u,v in shifts]))
    maps = []
    for u,v in shifts:
        old_map = [28*(j+1)%84+(i+(u,v,-u-v)[j])%28 for j in range(3) for i in range(28)]
        row = [None]*P
        for a in old_labels:
            b = old_map[a]
            row[name[a]] = name[b if b else old_map[0]]
        assert sum(cycle_length(row,a)==2 for a in range(P))==2
        assert all(cycle_length(row,a) in (2,3) for a in range(P))
        maps.append(row)
    lookup = verify_book(maps)
    assert all(a==c or parts[a]!=parts[c] for a,b,c in lookup)
    cells = [(name,i) for name,row in template.items() for i in range(3,len(row))]
    parent = {cell:cell for cell in cells}

    def root(cell):
        while parent[cell]!=cell:
            cell = parent[cell]
        return cell

    for t in ties:
        a,b = map(tuple,t["cells"])
        parent[root(a)] = root(b)
    code = {cell:rng.randrange(k) for cell in sorted(set(map(root,cells)))}
    rows = {name:row[:3] for name,row in template.items()}
    inputs = [code[root(c)] for c in cells]
    assert len(set(inputs))==k
    for (panel,_),idx in zip(cells,inputs,strict=True):
        a,b = rows[panel][-2:]
        c = emit(maps[idx],a,b)
        assert lookup[a,b,c]==idx
        rows[panel].append(c)
    return dict(rows=rows,inputs=inputs,maps=maps,parts=parts,shifts=shifts)


def close(edges):
    mapping = {}
    inverse = {}
    for a,b in edges:
        if mapping.get(a,b)!=b or inverse.get(b,a)!=a:
            return None
        mapping[a],inverse[b] = b,a
    closed = mapping.copy()
    for a,b in mapping.items():
        if a==b or b not in mapping:
            continue
        c = mapping[b]
        if c==a:
            continue
        if c in mapping and mapping[c]!=a or a in inverse and inverse[a]!=c:
            return None
        closed[c] = a
    return tuple(sorted(closed.items()))


def possibilities(triples,forced,universe,allow_two=True):
    modes = {close(forced)}
    assert None not in modes
    for a,b,c in triples:
        branches = (((a,c),),((a,b),(b,c)))
        modes = {result for known in modes for branch in branches
                 if (result := close((*known,*branch))) is not None}
    valid = []
    for mode in modes:
        mapping = dict(mode)
        if not allow_two and any(a!=b and mapping.get(b)==a for a,b in mode):
            continue
        if not allow_two:
            unpaired = sum(a!=b and b not in mapping for a,b in mode)
            available = universe - len(set(mapping) | set(mapping.values()))
            if unpaired > available:
                continue
        valid.append(mode)
    return valid


def literal_data(rows):
    return {(p,i):tuple(r[i-2:i+1]) for p,r in rows.items() for i in range(3,len(r))}


def certificates(data):
    observed = defaultdict(lambda: defaultdict(list))
    for cell,(a,b,c) in data.items():
        if a!=c:
            observed[a,c][b].append(cell)
    repeats = {pair:mids for pair,mids in observed.items() if len(mids)>1}
    reciprocal = [(a,c) for a,c in sorted(repeats) if a<c and (c,a) in repeats]
    return repeats,reciprocal


def clique(data):
    pairs = {}
    for cell,(a,b,c) in data.items():
        if a!=c:
            pairs.setdefault(tuple(sorted((a,c))),cell)
    neighbors = defaultdict(set)
    for a,b in pairs:
        neighbors[a].add(b)
        neighbors[b].add(a)
    best = []

    def visit(seq,candidates):
        nonlocal best
        if len(seq)>len(best):
            best = seq
        pool = set(candidates)
        for candidate in sorted(candidates):
            if len(seq)+len(pool)<=len(best):
                break
            pool.remove(candidate)
            visit([*seq,candidate],pool & neighbors[candidate])

    visit([],neighbors)
    proof = [dict(edge=[a,b],cell=pairs[a,b],triple=data[pairs[a,b]])
             for a,b in itertools.combinations(best,2)]
    return dict(labels=best,proof=proof)


def local(data,repeats,reciprocal,ties,k,allow_two=True):
    parent = {triple:triple for triple in data.values()}

    def root(triple):
        while parent[triple]!=triple:
            triple = parent[triple]
        return triple

    def union(a,b):
        parent[root(b)] = root(a)

    forced = {}
    for (a,c),mids in repeats.items():
        triples = [(a,b,c) for b in mids]
        left,*others = triples
        forced[a,c] = left
        for right in others:
            union(left,right)
    if not allow_two and reciprocal:
        return dict(status="FORCED_TWO_CYCLE",pair=reciprocal[0])
    for a,c in reciprocal:
        union(forced[a,c],forced[c,a])
    for t in ties:
        a,b = map(tuple,t["cells"])
        union(data[a],data[b])
    groups = defaultdict(list)
    edges = defaultdict(list)
    for triple in parent:
        groups[root(triple)].append(triple)
    for pair,triple in forced.items():
        edges[root(triple)].append(pair)
    empty = []
    for key,triples in groups.items():
        if close(edges[key]) is None or not possibilities(sorted(triples),edges[key],k,allow_two):
            empty.append(dict(triples=triples,forced=edges[key]))
    return dict(status="EMPTY" if empty else "LOCAL_PASS",groups=len(groups),empty=empty)


def preflight():
    tested = valid_pairs = 0
    for n in (4,5):
        states = tuple(itertools.permutations(range(n),2))
        maps = [p for p in itertools.permutations(range(n))
                if all(cycle_length(p,a)<=3 for a in range(n))]
        outputs = {p:[emit(p,a,b) for a,b in states] for p in maps}
        for p,q in itertools.combinations(maps,2):
            if any(x==y for x,y in zip(outputs[p],outputs[q])):
                continue
            data = {(i,j):(a,b,outputs[m][j]) for i,m in enumerate((p,q))
                    for j,(a,b) in enumerate(states)}
            repeat,both = certificates(data)
            assert all(any(m[a]==c for m in (p,q)) for a,c in repeat)
            assert all(any(m[a]==c and m[c]==a for m in (p,q)) for a,c in both)
            valid_pairs += 1
        triples = [(a,b,c) for a,b in states for c in range(n) if c!=b]
        for small in itertools.combinations(triples,2):
            for two in (True,False):
                exact = [p for p in maps if (two or all(cycle_length(p,a)!=2 for a in range(n)))
                         and all(emit(p,a,b)==c for a,b,c in small)]
                local_modes = possibilities(small,[],n,two)
                assert bool(local_modes)==bool(exact)
                tested += 1
    return dict(mode_comparisons=tested,globally_unique_book_pairs=valid_pairs)


def main():
    full = read(CORPUS)["full"]
    ties = read(POLICY)["retained"]
    tiny = preflight()
    positive = [[27*((j+1)%3)+(i+(u,u,-2*u)[j])%27 for j in range(3) for i in range(27)]
                for u in range(17)]
    lookup = verify_book(positive)
    repeats,reciprocal = certificates(dict(enumerate(lookup)))
    assert repeats and not reciprocal and all(cycle_length(p,a)==3 for p in positive for a in range(81))
    cases = []
    for k in (17,26,0):
        source = construct(full,ties,k) if k else None
        data = literal_data(source["rows"] if source else full)
        assert len(data)==1009
        repeated,both = certificates(data)
        maximum = clique(data)
        if source:
            assert len(maximum["labels"])==3
            assert all(any(p[a]==c and p[c]==a for p in source["maps"]) for a,c in both)
        results = [local(data,repeated,both,policy,P) for policy in ([],ties)]
        if source:
            assert all(r["status"]=="LOCAL_PASS" for r in results)
        copies = [dict(pair=(a,c),forward=[cells[0] for cells in repeated[a,c].values()],
                       backward=[cells[0] for cells in repeated[c,a].values()]) for a,c in both]
        print(k,len(repeated),len(both),maximum["labels"],[r["status"] for r in results],flush=True)
        cases.append(dict(k=k,source=source,repeated=len(repeated),reciprocal=copies,
                          no_two=local(data,repeated,both,[],P,False)["status"],
                          clique=maximum,short_cases=results))
    hashes = {p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in
              (CORPUS,POLICY,HERE/"PLAN.md",Path(__file__))}
    with (HERE/"result.json").open("x",encoding="utf-8") as handle:
        json.dump(dict(cases=cases,preflight=tiny,three_cycle_control_states=len(lookup),
                       hashes=hashes),handle,separators=(",",":"))


if __name__=="__main__":
    main()
