import hashlib
import itertools
import json
import random
import time
from collections import defaultdict, deque
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT/"data/corpus.json"
P = 83
FULL = (1<<P)-1
BOOK_SIZE = 40
ANCHORS = [(17,5,36),(17,73,36),(36,13,17),(36,47,17)]
POWERS = [pow(2,x,P) for x in range(P-1)]
BITS = [1<<x for x in range(P)]


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path,value):
    path.write_text(json.dumps(value,indent=2)+"\n",encoding="ascii")


def mask(values):
    return sum(BITS[x] for x in set(values))


def vals(bits):
    while bits:
        bit = bits & -bits
        yield bit.bit_length()-1
        bits ^= bit


def shift(value,i):
    return ((value<<i)|(value>>(P-i))) & FULL


def books():
    inventory = set()
    for i,j in itertools.combinations_with_replacement(range(BOOK_SIZE),2):
        gaps = [2]*BOOK_SIZE
        gaps[i] += 1
        gaps[j] += 1
        positions = list(itertools.accumulate([0]+gaps))
        assert positions[-1]==82
        if 41 in positions:
            book = tuple(sorted(POWERS[x] for x in positions[:-1]))
            assert len(book)==40 and not set(book)&{2*u%P for u in book}
            inventory.add(book)
    return sorted(inventory)


def advance(a,b,u):
    landing = (a+u)%P
    return (landing+u)%P if landing==b else landing


def connector(start,goal):
    queue = deque([start])
    prev = {start:None}
    while goal not in prev:
        a,b = queue.popleft()
        for u in (1,82,0):
            new = (b,advance(a,b,u))
            if new not in prev:
                prev[new] = ((a,b),u)
                queue.append(new)
    steps = []
    while goal!=start:
        goal,u = prev[goal]
        steps.append(u)
    return steps[::-1]


def plant(template,book,seed):
    rng = random.Random(seed)
    remaining = sorted(set(range(P))-{17,36})
    rng.shuffle(remaining)
    ring = [17,36]+remaining
    ranks = {x:i for i,x in enumerate(ring)}
    jumps = (0,*book)
    rows = {}
    traces = {}
    for i,(p,source) in enumerate(template.items()):
        row = source[:3]
        codes = []
        if i<len(ANCHORS):
            a,b,c = map(ranks.__getitem__,ANCHORS[i])
            codes.extend(connector(tuple(ranks[x] for x in row[-2:]),(a,b)))
            codes.append((c-a)%P)
        assert len(codes)<=len(source)-3
        codes.extend(rng.choices(jumps,k=len(source)-3-len(codes)))
        for u in codes:
            a,b = (ranks[x] for x in row[-2:])
            c = advance(a,b,u)
            assert [v for v in jumps if advance(a,b,v)==c]==[u]
            assert advance(c,b,-u)==a
            row.append(ring[c])
        rows[p] = row
        traces[p] = codes
    return dict(rows=rows,ring=ring,book=book,seed=seed,inputs_sha256=sha(json.dumps(traces).encode()))


def observed(rows):
    directed = defaultdict(set)
    for seq in rows.values():
        for a,b,c in zip(seq[1:],seq[2:],seq[3:]):
            assert a!=b and b!=c
            if a!=c:
                directed[a,c].add(b)
    assert all(b in directed[a,c] for a,b,c in ANCHORS)
    assert len(directed[17,36])>=2 and len(directed[36,17])>=2
    return directed


def perfect(dom):
    assigned = [-1]*P

    def visit(label, seen):
        for slot in vals(dom[label]):
            if slot in seen:
                continue
            seen.add(slot)
            if assigned[slot]==-1 or visit(assigned[slot],seen):
                assigned[slot] = label
                return True
        return False

    return all(visit(label,set()) for label in sorted(range(P),key=lambda x:dom[x].bit_count()))


def binary_support(A,C,D):
    if A.bit_count() + D[0].bit_count()>P and C.bit_count() + D[0].bit_count()>P:
        return A,C
    sa = sc = 0
    for a in vals(A):
        good = C&D[a]
        if good:
            sa |= BITS[a]
            sc |= good
    return sa,sc


def triple_support(A,B,C,U,twice):
    if A.bit_count()>43 and C.bit_count()>43 and B.bit_count()>=3:
        return A,B,C
    sa = sb = sc = 0
    doubled_middle = mask(2*b%P for b in vals(B))
    for a in vals(A):
        normal = C&U[a]
        if B.bit_count()<=2 and B&BITS[a]:
            if B.bit_count()==1:
                normal = 0
            else:
                normal &= ~(B^BITS[a])
        if normal:
            one_end = normal if normal.bit_count()==1 else 0
            sb |= B & ~(BITS[a]|one_end)
        bumped = C&twice[a]&shift(doubled_middle,(-a)%P)
        if bumped and sb!=B:
            sb |= mask((a+c)*42%P for c in vals(bumped))
        if normal|bumped:
            sa |= BITS[a]
            sc |= normal|bumped
    return sa,sb,sc


def propagate(directed,book):
    book_mask = mask(book)
    double_mask = mask(2*u%P for u in book)
    U = [shift(book_mask,i) for i in range(P)]
    twice = [shift(double_mask,i) for i in range(P)]
    combined = {}
    triple = []
    for (a,c),mids in directed.items():
        available = book_mask if len(mids)>1 else book_mask|double_mask
        if len(mids)==1:
            triple.append((a,next(iter(mids)),c))
        x,y = sorted((a,c))
        if a!=x:
            available = mask((-d)%P for d in vals(available))
        combined[x,y] = combined.get((x,y),FULL)&available
    rotations = {D:[shift(D,i) for i in range(P)] for D in set(combined.values())}
    binary = [(a,c,rotations[D]) for (a,c),D in sorted(combined.items())]
    dom = [FULL]*P
    dom[17],dom[36] = BITS[0],BITS[1]
    while True:
        before = dom[:]
        fixed = [d for d in dom if d.bit_count()==1]
        if len(set(fixed))!=len(fixed):
            return "duplicate_singleton",dom
        forbidden = sum(fixed)
        for i,d in enumerate(dom):
            if d.bit_count()>1:
                dom[i] &= ~forbidden
        for a,c,D in binary:
            dom[a],dom[c] = binary_support(dom[a],dom[c],D)
            if not dom[a] or not dom[c]:
                return "binary",dom
        for a,b,c in triple:
            dom[a],dom[b],dom[c] = triple_support(dom[a],dom[b],dom[c],U,twice)
            if not dom[a] or not dom[b] or not dom[c]:
                return "triple",dom
        if before==dom:
            status = "survives" if perfect(dom) else "no_matching"
            return status,dom


def antipodes(book):
    return sum((-u)%P in book for u in book)//2


def main():
    output = HERE/"result.json"
    assert not output.exists()
    inventory = books()
    template = read(CORPUS)["full"]
    plants = [plant(template,min(inventory,key=lambda b:(direction*antipodes(b),b)),943000+i)
              for i,direction in enumerate((1,-1))]
    source_path = HERE/"sources.json"
    save(source_path,plants)
    cases = []
    for i,rows in enumerate([p["rows"] for p in plants]+[template]):
        assert sum(map(len,rows.values()))==1036
        relations = observed(rows)
        statuses = []
        start = time.monotonic()
        for book in inventory:
            status,dom = propagate(relations,book)
            if i<2 and book==plants[i]["book"]:
                assert status=="survives"
                assert all(dom[label]&BITS[j] for j,label in enumerate(plants[i]["ring"]))
            statuses.append(dict(status=status,domain_sizes=[d.bit_count() for d in dom],
                                 domain_sha256=sha(json.dumps(dom).encode())))
            assert time.monotonic()-start<90
        cases.append(dict(statuses=statuses,seconds=time.monotonic()-start))
        print(i,len(inventory),sum(s["status"]=="survives" for s in statuses),round(cases[-1]["seconds"],3),flush=True)
    deps = [CORPUS,source_path,Path(__file__).resolve(),HERE/"PLAN.md"]
    save(output,dict(books=inventory,cases=cases,hashes={p.relative_to(ROOT).as_posix():sha(p.read_bytes()) for p in deps},
                     key_hashes=[sha(bytes(p["ring"])) for p in plants]))


if __name__=="__main__":
    main()
