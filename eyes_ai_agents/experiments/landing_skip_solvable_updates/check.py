import hashlib
import itertools
import json
import random
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def partition(rows,case):
    group = {i:{i} for i in range(83)}
    following = defaultdict(set)
    count = 0
    for name,word in rows.items():
        for a,b,c in zip(word[1:],word[2:],word[3:]):
            assert a!=b and b!=c
            merged = group[a]|group[c]
            for i in merged:
                group[i] = merged
            following[a,b].add(c)
            count += 1
    assert count==1009
    check = sorted({tuple(sorted(v)) for v in group.values()})
    assert [list(c) for c in check]==case["components"]
    for component,proof in zip(check,case["spanning_tree"],strict=True):
        seen = {component[0]}
        for a,c,name,i in proof:
            assert a in seen and c not in seen
            assert {a,c}=={rows[name][i-2],rows[name][i]}
            seen.add(c)
        assert sorted(seen)==list(component)
    observed = case["successors"]
    x,y = observed["state"]
    assert len(following[x,y])==observed["count"]==max(map(len,following.values()))
    assert set(following[x,y])=={value for value,_ in observed["outcomes"]}
    for v,locations in observed["outcomes"]:
        for p,i in locations:
            assert rows[p][i-2:i+1]==[x,y,v]
    return dict(sizes=list(map(len,check)),maximum=observed["count"],
                state=observed["state"],outcomes=sorted(following[x,y]))


def exhaustive():
    result = []
    for p in (3,5,7,11):
        codes = [(s,b) for s in range(1,p) for b in range(p)]
        good = bad = 0
        def reduce_map(table,x,excluded):
            position = table[x]
            while position==excluded:
                position = table[position]
            return position
        for (a,b),(c,d) in itertools.combinations(codes,2):
            expected = a==c==1 and (2*b-d)%p and (2*d-b)%p
            u,v = ([ (s*x+t)%p for x in range(p)] for s,t in ((a,b),(c,d)))
            actual = all(reduce_map(u,x,y)!=reduce_map(v,x,y) for x,y in itertools.permutations(range(p),2))
            assert bool(expected)==actual
            good += actual
            bad += not actual
        result.append(dict(field=p,compatible=good,incompatible=bad))
    return result


def main():
    path = HERE/"result.json"
    saved = read(path)
    for rel,digest in saved["hashes"].items():
        assert sha(ROOT/rel)==digest
    actual = read(ROOT/"data/corpus.json")["full"]
    control = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    negative = read(HERE/"two_orbits.json")
    generator = random.Random(961000)
    tail = sorted(set(range(83))-{5,66})
    generator.shuffle(tail)
    assert negative["cycles"]==[[66,*tail[:40]],[5,*tail[40:]]]
    where = {c:(turn,position) for turn in negative["cycles"] for position,c in enumerate(turn)}
    for p,trace in negative["rows"].items():
        assert trace[:3]==actual[p][:3] and len(trace)==len(actual[p])
        for a,b,c in zip(trace[1:],trace[2:],trace[3:]):
            turn,i = where[a]
            input_ = generator.choice((0,1,3))
            j = (i+input_)%len(turn)
            assert b not in turn and c==turn[j]
    scopes = [c["rows"] for c in control]+[negative["rows"],actual]
    overview = [partition(s,r) for s,r in zip(scopes,saved["cases"],strict=True)]
    tests = exhaustive()
    assert sum(t["compatible"]+t["incompatible"] for t in tests)==saved["preflight"]["affine_pairs"]
    audit = dict(status="PASS",cases=overview,exhaustive=tests,result_sha256=sha(path),
                 checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="ascii")
    print(audit)


if __name__=="__main__":
    main()
