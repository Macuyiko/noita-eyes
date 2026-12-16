import itertools
import json
from collections import defaultdict

from run import CORPUS, HERE, POLICY, ROOT, read, sha


def value(p,a,b):
    first = p[a]
    return p[first] if first==b else first


def length(p,a):
    stop = p[a]
    i = 1
    while stop!=a:
        stop = p[stop]
        i += 1
    return i


def trace(p,q,cells):
    # p is the input of the first tie and q the input of the second.
    return (value(p,*cells[0][:2])==cells[0][2]
            and value(p,*cells[1][:2])==cells[1][2]
            and value(q,*cells[2][:2])==cells[2][2]
            and value(q,*cells[3][:2])==cells[3][2])


def compatible_lookup(permutations,states):
    index = defaultdict(int)
    for i,perm in enumerate(permutations):
        bit = 1<<i
        for a,b in states:
            index[a,b,value(perm,a,b)] |= bit
    return index


def audit_modes(cells):
    symbols = sorted({x for row in cells for x in row})
    n = len(symbols)
    assert n==9
    literal = [tuple(symbols.index(a) for a in t) for t in cells]
    choices = [defaultdict(list) for _ in range(2)]
    for p in itertools.permutations(range(n)):
        for index, (first,second) in enumerate((literal[:2],literal[2:])):
            if value(p,*first[:2])==first[2] and value(p,*second[:2])==second[2]:
                a,b,_ = second if index==0 else first
                choices[index][p[a]==b].append(p)
    states = list(itertools.permutations(range(n),2))
    outputs = []
    for left_skip,right_skip in itertools.product((False,True),repeat=2):
        left = choices[0][left_skip]
        right = choices[1][right_skip]
        index = compatible_lookup(right,states)
        longs = defaultdict(int)
        for i,q in enumerate(right):
            longs[length(q,literal[2][0])>3] |= 1<<i
        best = (3,None,None)
        counts = defaultdict(int)
        for p in left:
            collisions = 0
            for a,b in states:
                collisions |= index[a,b,value(p,a,b)]
            long = length(p,literal[1][0])>3
            for second_long,active in longs.items():
                acceptable = active & ~collisions
                counts[long,second_long] += acceptable.bit_count()
                if acceptable and long+second_long<best[0]:
                    j = (acceptable & -acceptable).bit_length()-1
                    best = (long+second_long,p,right[j])
        assert best[0] == (2 if left_skip==right_skip else 1)
        _,p,q = best
        assert trace(p,q,literal)
        remaining = sorted(set(range(83))-set(symbols))
        book = [[None]*83 for _ in (p,q)]
        for i,perm in enumerate((p,q)):
            for j,a in enumerate(symbols):
                book[i][a] = symbols[perm[j]]
            for j,a in enumerate(remaining):
                book[i][a] = remaining[(j+i)%len(remaining)]
        assert trace(*book,cells)
        verify_maps(book)
        outputs.append(dict(skip=[left_skip,right_skip],minimum_long=best[0],
                            counts=[dict(long=[a,b],count=c) for (a,b),c in sorted(counts.items())],
                            cycle_lengths=[length(book[i],cells[i+1][0]) for i in (0,1)],book=book))
    return outputs


def verify_maps(maps):
    n = len(maps[0])
    inv = [{b:a for a,b in enumerate(p)} for p in maps]
    assert all(len(p)==n and sorted(p)==list(range(n)) for p in maps)
    for a,b in itertools.permutations(range(n),2):
        found = set()
        for p,reverse in zip(maps,inv,strict=True):
            c = value(p,a,b)
            assert c!=b and c not in found
            found.add(c)
            assert value(reverse,c,b)==a


def verify_control(plant,raw,ties):
    maps = plant["maps"]
    rows = plant["rows"]
    for perm in maps:
        assert sum(perm[perm[a]]==a for a in range(83))==2
        assert all(length(perm,a) in (2,3) for a in range(83))
    verify_maps(maps)
    pair_owner = {}
    for u,p in enumerate(maps):
        for a,b in enumerate(p):
            assert pair_owner.setdefault(tuple(sorted((a,b))),u)==u
    observed = {}
    for panel,row in rows.items():
        assert len(row)==len(raw[panel]) and row[:3]==raw[panel][:3]
        for i in range(3,len(row)):
            a,b,c = row[i-2:i+1]
            if a!=c:
                code = pair_owner[tuple(sorted((a,c)))]
                assert value(maps[code],a,b)==c
            else:
                code, = (u for u,p in enumerate(maps) if value(p,a,b)==c)
            observed[panel,i] = code
    assert len(observed)==1009
    assert list(observed.values())==plant["codes"]
    assert all(observed[tuple(l)]==observed[tuple(r)] for l,r in (t["cells"] for t in ties))
    assert sha(bytes(x for p in maps for x in p))==plant["known_book_sha256"]
    assert sha(bytes(observed.values()))==plant["known_input_sha256"]
    return dict(code_count=len(maps),support_pairs=len(pair_owner),
                raw_sha256=sha(bytes(x for row in rows.values() for x in row)))


def main():
    artifact = HERE/"result.json"
    source = read(artifact)
    assert all(sha((ROOT/path).read_bytes())==x for path,x in source["hashes"].items())
    raw = read(CORPUS)["full"]
    ties = read(POLICY)["retained"]
    controls = [verify_control(x["plant"],raw,ties) for x in source["cases"][:2]]
    outcomes = source["cases"][-1]["results"]
    assert [case["mask"] for case in outcomes if case["status"]!="LOCAL_PASS"]==[3,7]
    core = outcomes[-1]["core"]
    chosen = core["ties"]
    assert len(chosen)==2 and all(x in ties for x in chosen)
    locations = list(itertools.chain.from_iterable(t["cells"] for t in chosen))
    rows = [raw[panel][i-2:i+1] for panel,i in locations]
    assert rows == [r for t in chosen for r in (t["left"],t["right"])]
    assert rows[0][2]==rows[3][2] and set(rows[0][:2]).isdisjoint(rows[3][:2])
    assert rows[1][0]==rows[2][2] and rows[1][2]==rows[2][0]
    verification = audit_modes(rows)
    files = (artifact,HERE/"CERTIFICATE_PLAN.md",HERE/"check.py")
    report = dict(status="PASS",controls=controls,coordinates=locations,triples=rows,
                  modes=verification,hashes={p.name:sha(p.read_bytes()) for p in files})
    (HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")
    print([(m["skip"],m["minimum_long"],m["cycle_lengths"]) for m in verification])


if __name__=="__main__":
    main()
