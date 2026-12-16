import hashlib
import itertools
import json
import math
from collections import Counter, deque
from functools import lru_cache
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
OLD = HERE.parent/"perfect_iso_visible_suffix/long.json"
N = 83
WINDOWS = {
    "H1": ("E2",39,"E2",74,32),
    "H2": ("E4",57,"E5",58,33),
    "H3": ("E4",68,"W4",71,34),
    "H5": ("W1",29,"E2",34,28),
    "stutter": ("E1",33,"W1",33,17),
}


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def components(mapping,n):
    untouched = set(range(n))
    targets = set(mapping.values())
    paths,cycles = [],[]
    for root in sorted(untouched-targets):
        seq = [root]
        while seq[-1] in mapping:
            seq.append(mapping[seq[-1]])
        untouched.difference_update(seq)
        paths.append(seq)
    while untouched:
        root = min(untouched)
        seq = [root]
        while mapping[seq[-1]]!=root:
            seq.append(mapping[seq[-1]])
        untouched.difference_update(seq)
        cycles.append(seq)
    assert sum(map(len,paths))+sum(map(len,cycles))==n
    return paths,cycles


@lru_cache(maxsize=50000)
def pack(larger,bins):
    if not larger:
        return True
    value,*later = larger
    for size in set(bins):
        if size<value:
            continue
        remaining = list(bins)
        remaining.remove(size)
        remaining.append(size-value)
        if pack(tuple(later),tuple(sorted(remaining))):
            return True
    return False


def affinity(mapping,n):
    pieces,closed = components(mapping,n)
    used = Counter(map(len,closed))
    profiles = [(1,)*n,(n,)]
    profiles.extend((1,)+(d,)*((n-1)//d) for d in range(2,n) if (n-1)%d==0)
    plausible = []
    for profile in profiles:
        capacity = Counter(profile)
        if any(count>capacity[length] for length,count in used.items()):
            continue
        free = tuple(sorted((capacity-used).elements()))
        blocks = tuple(sorted((len(path) for path in pieces if len(path)>1),reverse=True))
        if pack(blocks,free):
            plausible.append(dict(kind="identity" if len(profile)==n else "translation" if len(profile)==1
                                 else "multiplier",cycle_length=profile[-1]))
    return plausible


def raw_map(rows,window,start,end):
    p,s,q,t,_ = window
    values = list(zip(rows[p][s+start:s+end],rows[q][t+start:t+end],strict=True))
    mapping = dict(values)
    assert len(set(mapping.values()))==len(mapping) and all(mapping[a]==b for a,b in values)
    return mapping


def min_interval(rows,window,trim):
    trials = 0
    _,s,_,t,n = window
    for k in range(1,n-trim+1):
        for first in range(trim,n-k+1):
            m = raw_map(rows,window,first,first+k)
            trials += 1
            if not affinity(m,N):
                return dict(offset=(first,first+k),left=(s+first,s+first+k),
                            right=(t+first,t+first+k),pairs=sorted(m.items()),checks=trials)
    return dict(offset=None,checks=trials)


def composition_scan(rows,names,trim):
    ops = []
    for name in names:
        window = WINDOWS[name]
        m = raw_map(rows,window,trim,window[-1])
        ops.append(m)
    ops += [{b:a for a,b in p.items()} for p in ops]
    queue = deque([({},[])])
    seen = set()
    trials = 0
    while queue:
        m,word = queue.popleft()
        if len(word)==4:
            continue
        for i,q in enumerate(ops):
            product = q if not word else {a:q[b] for a,b in m.items() if b in q}
            if not product:
                continue
            code = tuple(sorted(product.items()))
            if code in seen:
                continue
            seen.add(code)
            path = [*word,i]
            trials += 1
            if not affinity(product,N):
                return dict(word=path,pairs=code,checks=trials,
                            paths=components(product,N)[0],closed=components(product,N)[1])
            queue.append((product,path))
    return dict(word=None,checks=trials)


def small_affine():
    n = 5
    perms = list(itertools.permutations(range(n)))
    allowed = set()
    for chart in perms:
        for slope in range(1,n):
            for shift in range(n):
                allowed.add(tuple(chart[(slope*chart.index(a)+shift)%n] for a in range(n)))
    checked = set()
    for p in perms:
        for count in range(n+1):
            for xs in itertools.combinations(range(n),count):
                pairs = tuple((i,p[i]) for i in xs)
                if pairs in checked:
                    continue
                checked.add(pairs)
                assert bool(affinity(dict(pairs),n)) == any(all(q[i]==x for i,x in pairs) for q in allowed)
    return dict(extensions=len(allowed),partial_maps=len(checked))


def permute(deck,move):
    return tuple(deck[x] for x in move)


def fibre(n,r,kind):
    m = n-r
    index = math.factorial(m)
    return index//2 if kind=="A" and m>=2 else index


def plant(kind):
    n = 5
    identity = tuple(range(n))
    rotate = (1,2,3,4,0)
    swap = (1,2,0,3,4) if kind=="A" else (1,0,2,3,4)
    moves = [rotate,swap]
    seen = {identity}
    todo = deque([identity])
    while todo:
        deck = todo.popleft()
        for m in moves:
            next_deck = permute(deck,m)
            if next_deck not in seen:
                seen.add(next_deck)
                todo.append(next_deck)
    assert len(seen)==fibre(n,0,kind)
    tested = 0
    for k in range(8):
        for word in itertools.product(range(2),repeat=k):
            out = Counter()
            for start in seen:
                d = start
                readout = []
                for u in word:
                    readout.append(d[u])
                    d = permute(d,moves[u])
                out[tuple(readout)] += 1
            assert all(count==fibre(n,len(set(seq)),kind) for seq,count in out.items())
            tested += 1
    return dict(group=kind,states=len(seen),words=tested,moves=moves)


def covered(rows,start):
    alphabet = {panel:set(row[start:]) for panel,row in rows.items()}
    values = {p:len(s) for p,s in alphabet.items()}
    found = []
    for size in range(1,len(alphabet)+1):
        reaches = {}
        for selection in itertools.combinations(alphabet,size):
            reaches[selection] = len(set().union(*(alphabet[p] for p in selection)))
        at_most = max(reaches.values())
        chosen = [list(k) for k,v in reaches.items() if v==at_most]
        found.append(dict(panels=size,coverage=at_most,examples=chosen,examined=len(reaches)))
    return dict(start=start,per_panel=values,combined=found)


def main():
    rows = read(CORPUS)["full"]
    assert sum(map(len,rows.values()))==1036
    assert set().union(*(set(r[3:]) for r in rows.values()))==set(range(N))
    assert all(N%i for i in range(2,math.isqrt(N)+1))
    proj = [(d,q) for d in range(2,8) for q in range(2,N)
            if sum(q**j for j in range(d))==N]
    assert proj==[(2,82)] and 82==2*41 and all(41%i for i in range(2,math.isqrt(41)+1))
    parts = [dict(name=name,trim=trim,**min_interval(rows,window,trim))
             for name,window in WINDOWS.items() for trim in (0,1)]
    products = [dict(names=names,trim=trim,**composition_scan(rows,names,trim))
                for names in (("H3","H5"),("H1","H2","H3")) for trim in (0,1)]
    hist = [covered(rows,start) for start in (1,3)]
    suffix = rows["W1"][37:51]
    assert len(set(suffix))==10
    report = dict(parts=parts,products=products,coverage=hist,projective_integers=proj,
                  suffix=dict(raw=(37,51),labels=len(set(suffix)),A=fibre(N,10,"A"),S=fibre(N,10,"S")),
                  small=small_affine(),plants=[plant(k) for k in ("A","S")],hashes={
                      p.relative_to(ROOT).as_posix():sha(p) for p in (CORPUS,OLD,HERE/"PLAN.md",Path(__file__))})
    with (HERE/"result.json").open("x",encoding="utf-8") as handle:
        json.dump(report,handle,separators=(",",":"))
    print([(r["name"],r["trim"],r["offset"]) for r in parts],flush=True)
    print([(r["names"],r["trim"],r["word"]) for r in products],flush=True)
    print([(r["start"],r["per_panel"],[b["coverage"] for b in r["combined"]]) for r in hist],flush=True)


if __name__=="__main__":
    main()
