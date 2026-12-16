import itertools
import json
import re

from pysat.solvers import Solver

from prepare import HERE, LABELS, ROOT, cases, read, sha


SIZE = len(LABELS)


def variable(a,b):
    return a*SIZE+b+1


def decoded_edges(group, pins):
    edges = set()
    used = set()
    for a,b,c in group:
        var = variable(a,c)
        assert (var in pins) != (-var in pins)
        if var in pins:
            edges.add((a,c))
            used.add(var)
        else:
            edges.update(((a,b),(b,c)))
            used.add(-var)
    return edges, used


def ends_in_collision(reason, pins):
    (a,b),(x,c) = reason["edges"]
    if reason["kind"] == "source":
        assert a == x and b != c
    elif reason["kind"] == "target":
        assert b == c and a != x
    else:
        assert reason["kind"] == "shortcut" and b == x and a != b
        assert variable(a,c) in pins
        return {variable(a,c)}
    return set()


def path_proof(reason, pins, classes):
    current, destination = map(tuple,reason["edges"])
    used = ends_in_collision(reason,pins)
    for left,index,right in reason["path"]:
        assert tuple(left) == current
        edges, required = decoded_edges(classes[index],pins)
        assert tuple(left) in edges and tuple(right) in edges
        current = tuple(right)
        used.update(required)
    assert current == destination
    return used


def independent_partition(table, classes):
    parent = { (a,b): (a,b) for a,bx in enumerate(table) for b in bx }
    support = {variable(a,b) for a,b in parent}

    def find(u):
        while parent[u] != u:
            u = parent[u]
        return u

    for group in classes:
        pins = {variable(a,c) if variable(a,c) in support else -variable(a,c) for a,b,c in group}
        edges,_ = decoded_edges(group,pins)
        items = sorted(edges)
        for edge in items[1:]:
            parent[find(edge)] = find(items[0])
    return {u:find(u) for u in parent}, support


def validate_local(record, table, classes):
    groups,pins = independent_partition(table,classes)
    full = pins | {-v for v in range(1,SIZE*SIZE+1) if v not in pins}
    for kind,reason in record["examples"].items():
        path_proof(dict(kind=kind,**reason),full,classes)
    for hall in record["hall"]:
        b = hall["middle"]
        left = hall["left"]
        assert all(b in table[a] for a in left)
        pairs = {int(a):c for a,c in hall.get("pairings",{}).items()}
        assert all(groups[a,b] == groups[b,c] for a,c in pairs.items())
        neighbors = set()
        for a,c in itertools.product(left,table[b]):
            if (a==b or c not in table[a]) and (
                    not hall["forced"] or (pairs[a]==c if a in pairs else c not in pairs.values())):
                neighbors.add(c)
        assert neighbors == set(hall["right"]) and len(neighbors) < len(left)


def validate_refit(record, classes, true_table):
    verified = set()
    true = {variable(a,b) for a,row in enumerate(true_table) for b in row} if true_table else None
    for reason in record["cuts"]:
        clause = tuple(reason["clause"])
        assert clause not in verified
        verified.add(clause)
        premise = {-lit for lit in clause}
        assert all(-lit not in premise for lit in premise)
        assert premise == path_proof(reason,premise,classes)
        if true is not None:
            assert any(lit in true if lit>0 else -lit not in true for lit in clause)
    assert sum(r["cuts"] for r in record["proposals"]) == len(verified)
    assert record["status"] == "LOCAL_PASS"
    table = record["table"]
    k = record["k"]
    assert all(len(set(row)) == k for row in table)
    assert all(sum(c in row for row in table) == k for c in LABELS)
    comp,pins = independent_partition(table,classes)
    assert all(any(lit in pins if lit>0 else -lit not in pins for lit in clause)
               for clause in verified)
    for b in LABELS:
        outs = {comp[b,c] for c in table[b]}
        ins = {comp[a,b]:a for a in LABELS if b in table[a]}
        assert len(outs)==len(ins)==k
        forced = {}
        for c in table[b]:
            a = ins.get(comp[b,c])
            assert a is None or a == b or c not in table[a]
            if a is not None:
                forced[a] = c
        pairings = {(a,c):variable(a,c) for a in ins.values() for c in table[b]
                    if (a == b or c not in table[a])
                    and (forced[a] == c if a in forced else c not in forced.values())}
        with Solver(name="minicard") as sat:
            for line in ([[i for (x,c),i in pairings.items() if a == x] for a in ins.values()]
                         + [[i for (a,y),i in pairings.items() if c == y] for c in table[b]]):
                sat.add_clause(line)
                sat.add_atmost(line,1)
            assert sat.solve()
    return len(verified)


def check_native(data, classes, table, plant):
    path = HERE / (data["name"] + ".cnf")
    log = path.with_suffix(".log")
    assert sha(path) == data["formula_sha256"]
    assert sha(log) == data["native"]["log_sha256"]
    raw = re.sub(r"\x1b\[[0-9;]*m","",log.read_text(encoding="utf-8",errors="replace"))
    assert re.findall(r"^s (\w+)$",raw,re.M) == [data["native"]["verdict"]]
    assert f"Successfully parsed {data['clauses']} clauses (filtered out: 0) with {data['vars']} variables" in raw
    counters = re.findall(r"^c\| K(\d+)\s*\|\s*(\d+)\s*\|\s*\d+\s*\|\s*\d+\s*\|\s*(\d+)", raw,re.M)
    assert [int(i) for i,_,_ in counters] == list(range(16))
    assert all(int(c)>0 and int(d)>0 for _,c,d in counters)
    comp,_ = independent_partition(table,classes)
    groups = list(dict.fromkeys(comp.values()))
    k = len(table[0])
    ring = plant["ring"]
    known_codes = [(ring.index(b)-ring.index(0))%SIZE for b in table[0]]
    primary = len(groups)*k
    assignment = set()
    for i,(a,b) in enumerate(groups):
        color = known_codes.index((ring.index(b)-ring.index(a))%SIZE)
        assignment.add(i*k+color+1)
        assignment.update(primary+i*(k-1)+step+1 for step in range(color,k-1))
    count = 0
    with path.open("rb") as handle:
        header = handle.readline().split()
        assert header[:2] == [b"p",b"cnf"] and list(map(int,header[2:])) == [data["vars"],data["clauses"]]
        for count, line in enumerate(handle,1):
            for field in line.split():
                literal = int(field)
                if literal == 0:
                    raise AssertionError((data["name"],count))
                if (literal in assignment if literal>0 else -literal not in assignment):
                    break
            else:
                raise AssertionError((data["name"],count))
    assert count == data["clauses"]
    return dict(name=data["name"], verified_witness_clauses=count,
                native=data["native"]["verdict"], conflicts=sum(int(c) for _,c,_ in counters),
                decisions=sum(int(d) for _,_,d in counters))


def main():
    local, refinements, native = (read(HERE/name) for name in ("local.json","refine.json","native.json"))
    assert all(sha(ROOT/path)==digest for path,digest in local["hashes"].items())
    for name,digest in refinements["hashes"].items():
        path = HERE/name
        if not path.exists():
            path = HERE.parent/"landing_skip_permutation_modes"/name
        assert sha(path) == digest
    assert sha(HERE/"native.py") == native["code_sha256"]
    material = {name:(classes,table,source) for name,classes,table,source in cases()}
    for record in local["cases"]:
        classes,table,_ = material[record["name"]]
        assert table == record["support"]
        validate_local(record,table,classes)
    counts = {}
    for record in refinements["cases"]:
        classes,table,source = material[record["name"]]
        counts[record["name"]] = validate_refit(record,classes,table if source else None)
    checked = []
    assert len(native["cases"]) == 2
    for trial in native["cases"]:
        verified = check_native(trial,*material[trial["name"]])
        checked.append(verified)
        print(verified,flush=True)
    report = dict(status="PASS", cut_counts=counts, native=checked,
                  hashes={name:sha(HERE/name) for name in ("local.json","refine.json","native.json","check.py")})
    (HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="utf-8")


if __name__ == "__main__":
    main()
