import hashlib
import itertools
import json
import math
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def blocks(rows, windows, selections):
    cells = {(n,t):tuple(row[t-2:t+1]) for n,row in rows.items() for t in range(3,len(row))}
    links = {tri:set() for tri in cells.values()}
    for tri in links:
        if tri[0]==tri[2]:
            links[tri].add(("zero",))
    links[("zero",)] = {tri for tri in links if tri[0]==tri[2]}
    for i in selections:
        a,p,b,q,width = windows[i]
        for offset in range(1,width):
            x,y = cells[a,p+offset],cells[b,q+offset]
            links[x].add(y)
            links[y].add(x)
    groups, unseen = [],set(links)
    while unseen:
        stack = [unseen.pop()]
        component = set()
        while stack:
            node = stack.pop()
            if node!=("zero",):
                component.add(node)
            new = unseen.intersection(links[node])
            unseen -= new
            stack.extend(new)
        if component:
            groups.append(component)
    return groups,cells


def verify_case(rows, windows, record):
    groups,cells = blocks(rows,windows,record["policy"])
    assert len(groups)==record["input_classes"] and record["rounds"]==2
    assert record["status"]=="OPEN" and record["conflict"] is None and record["singleton_jumps"]==[0]
    expected = set()
    for group in groups:
        assert all(a==c for a,_,c in group) or all(a!=c for a,_,c in group)
        for x,y in itertools.combinations(group,2):
            if x[0]==y[0] and x[2]!=y[2]:
                expected.add(tuple(sorted([x[2],y[2]])))
            if x[2]==y[2] and x[0]!=y[0]:
                expected.add(tuple(sorted([x[0],y[0]])))
    assert expected=={tuple(x[:2]) for x in record["required_edges"]}
    for a,b,proof in record["required_edges"]:
        one,two = map(tuple,proof)
        assert any({one,two}<=g for g in groups)
        assert one[0]==two[0] and {one[2],two[2]}=={a,b} or one[2]==two[2] and {one[0],two[0]}=={a,b}
    assert all(not g["cycles"] for g in record["restricted_classes"])
    return cells


def five_label_orders():
    # Algebraic corollary of the discovered single adjacency. Fix 26 at
    # cyclic coordinate zero. Every projected order has positive arc lengths.
    first = (26,63,5)
    second = (26,79,57)
    possible = []
    raw_count = 0
    for tail in itertools.permutations([63,5,79,57]):
        order = (26,*tail)
        pos = {c:i for i,c in enumerate(order)}
        a,b = pos[first[2]],pos[second[2]]
        # Each excluded label reduces a forward distance by one iff inside it.
        correction = int(pos[first[1]]<a)-int(pos[second[1]]<b)
        # Tied distances require a signed difference of +/- 1.
        if correction != (1 if a>b else -1) or abs(a-b)!=1:
            continue
        possible.append(order)
        # One gap must be 1. Four positive gaps divide the remaining 82.
        raw_count += math.comb(81,3) * math.factorial(78)
    assert possible==[(26,63,57,5,79),(26,79,5,57,63)]
    assert raw_count*246 == math.factorial(82)
    return possible


def main():
    data = read(HERE/"result.json")
    for p,h in data["hashes"].items():
        assert sha(ROOT/p)==h
    old = HERE.parent/"suffix_ring_jump"
    sources = read(old/"sources.json")
    windows = read(old/"result.json")["windows"]
    actual = read(ROOT/"data/corpus.json")["full"]
    datasets = [s["rows"] for s in sources]+[actual]
    for rows,results in zip(datasets,data["outcomes"],strict=True):
        assert sum(map(len,rows.values()))==1036 and len(results)==7
        for case in results:
            cells = verify_case(rows,windows,case)
    assert cells["E4",69]==(26,79,57) and cells["W4",72]==(26,63,5)
    orders = five_label_orders()
    audit = dict(status="PASS",cases=21,exact_h3_hypothesis_cell_pair=[["E4",69],["W4",72]],
                 required_edge=[5,57],projected_orders=orders,ring_fraction_for_this_equality="1/246",
                 result_sha256=sha(HERE/"result.json"),checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2))
    print(audit)


if __name__=="__main__":
    main()
