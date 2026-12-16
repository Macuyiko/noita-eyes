"""Independent affine-state, fixed-schedule uniqueness and reserve replay."""

import hashlib
import json
import re
from pathlib import Path

from ortools.sat.python import cp_model

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PLANT = HERE.parent/"r3_shape_recovery/1.json"
P = 83
K = 37


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(name):
    raw = (HERE/f"{name}.json").read_bytes()
    x = json.loads(raw)
    for p,h in x["hashes"].items():
        assert sha((ROOT/p).read_bytes()) == h
    log = (HERE/f"{name}.log").read_bytes()
    match = re.search(rb"Starting search at ([0-9.]+)s",log)
    assert x["stats"]["log_sha256"] == sha(log)
    assert x["stats"]["search_started"] == (float(match[1]) if match else None)
    return x,sha(raw)


def replay(q, plant):
    """Replay current positions and physical origin state, not CP variables."""
    output, maps = {},{}
    transitions = plant["updates"]
    for p,raw in plant["ciphertext"].items():
        positions = {a:i for i,a in enumerate(q)}
        origins = list(range(P))
        states = []
        for c in raw:
            head = positions[c]
            if head >= K:
                break
            states.append((head,tuple(origins)))
            step = transitions[head == 0]
            inverse = {r:t for t,r in enumerate(step)}
            positions = {a:inverse[v] for a,v in positions.items()}
            origins = [origins[v] for v in step]
        maps[p] = states
        output[p] = [x for x,_ in states]
    return output,maps


def unique_given_schedule(plant, physical, report):
    q = plant["key"]
    allowed = {c:set(range(P)) for c in q}
    for p in plant["fit"]:
        for c,(h,origins) in zip(plant["ciphertext"][p],physical[p],strict=True):
            allowed[c] &= {origins[0]} if not h else set(origins[1:K])
    assert [len(allowed[c]) for c in range(P)] == report["domain_sizes"]
    loc = {c:i for i,c in enumerate(q)}
    # A non-key edge can be used by a perfect matching iff the edge lies
    # on an alternating cycle relative to the known matching.
    arcs = {c:{q[r] for r in slots if r != loc[c]} for c,slots in allowed.items()}
    reached = {}
    for c in arcs:
        todo = list(arcs[c])
        seen = set(todo)
        while todo:
            changed = arcs[todo.pop()]-seen
            seen.update(changed)
            todo.extend(changed)
        reached[c] = seen
    alternates = sum(c in reached[other] for c,others in arcs.items() for other in others)
    assert alternates == report["other_supported_edges"]
    assert (alternates == 0) == report["unique"]
    return sum(map(len,allowed.values())),alternates


def validate_fit(record, plant, nodes):
    outcome = record["outcome"]
    if outcome is None:
        assert record["stats"]["status"] == "UNKNOWN"
        return 0
    q = outcome["deck"]
    assert sorted(q) == list(range(P)) and sha(bytes(q)) == outcome["deck_sha256"]
    actual,physical = replay(q,plant)
    heads = {(i,c):h for i,c,h in outcome["heads"]}
    for i,(node,(flag,a,b)) in enumerate(zip(nodes,outcome["states"],strict=True)):
        for p,t in node.cells:
            head,origins = physical[p][t]
            c = plant["ciphertext"][p][t]
            assert (head == 0) == bool(flag) and head == heads[i,c]
            assert all((a*j+b)%P == v for j,v in enumerate(origins))
    reserve = {p:[len(actual[p]),sum(a == b for a,b in zip(actual[p],plant["tapes"][p]))]
               for p in plant["reserve"]}
    assert reserve == outcome["reserve"]
    assert outcome["chart_slots"] == sum(a == b for a,b in zip(q,plant["key"],strict=True))
    return sum(len(node.cells) for node in nodes)


def bits_exact(plant):
    from run import build, chart_of
    model,positions,_,_,_,_,_ = build(plant,"bits",True)
    s = cp_model.CpSolver()
    s.parameters.num_search_workers = 16
    s.parameters.max_time_in_seconds = 30
    status = s.solve(model)
    assert status in (cp_model.OPTIMAL,cp_model.FEASIBLE)
    assert chart_of(s,positions) == plant["key"]
    term_checks = 0
    for a in range(1,P):
        for h in range(K):
            production = sum((1<<i)*(a if h>>i&1 else 0) for i in range(6))
            assert production == h*a
            for b in range(P):
                as_origin = (h*a+b)%P
                wrap = (production+b-as_origin)//P
                assert 0 <= wrap <= K and as_origin == production+b-P*wrap
                term_checks += 1
    return term_checks


def main():
    from run import build
    plant = json.loads(PLANT.read_bytes())
    assert set(plant["fit"]).isdisjoint(plant["reserve"])
    data = json.loads((ROOT/"data/corpus.json").read_bytes())
    assert sum(len(data["full"][n]) for n in data["names"]) == 1036
    assert all(len(plant["ciphertext"][n]) == len(data["full"][n])-1 for n in data["names"])
    assert all(h not in plant["updates"][h == 0][:K] for h in range(K))
    true,positions = replay(plant["key"],plant)
    assert true == plant["tapes"]
    _,_,_,_,_,_,shape = build(plant,"native",True)
    records = {}
    total = 0
    support = None
    for name in ("oracle","native","bits"):
        x,h = read(name)
        records[name] = h
        total += validate_fit(x,plant,shape.nodes)
        if name == "oracle":
            support = unique_given_schedule(plant,positions,x["known_trigger_chart"])
            assert x["outcome"]["chart_slots"] == P
    checks = bits_exact(plant)
    receipt = dict(status="PASS",audit_code_sha256=sha(Path(__file__).read_bytes()),
                   results=records,physical_cells=sum(map(len,true.values())),
                   full_fit_equations=total,bit_wrap_cases=checks,known_schedule_slot_edges=support)
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt)


if __name__ == "__main__":
    main()
