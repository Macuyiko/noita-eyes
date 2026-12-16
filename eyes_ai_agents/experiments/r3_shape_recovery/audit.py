"""Independent full physical replay and tiny-key/projection checks."""

import hashlib
import json
from itertools import permutations
from pathlib import Path

from solver import Recovery

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(name):
    raw = (HERE/f"{name}.json").read_bytes()
    item = json.loads(raw)
    for path,value in item["hashes"].items():
        assert sha((ROOT/path).read_bytes()) == value
    return item,sha(raw)


def replay(deck, ciphertext, k, updates):
    tapes = {}
    invert = [{j:i for i,j in enumerate(m)} for m in updates]
    root = {c:x for x,c in enumerate(deck)}
    for panel,text in ciphertext.items():
        slots = root.copy()
        out = []
        for c in text:
            head = slots[c]
            if head >= k:
                break
            out.append(head)
            move = invert[head == 0]
            slots = {label:move[pos] for label,pos in slots.items()}
        tapes[panel] = out
    return tapes


def ties_hold(tapes, ties):
    return all([h == 0 for h in tapes[a][:t]] == [h == 0 for h in tapes[b][:t]] for a,b,t in ties)


def verify_projections(solver):
    # Enumerate literal paths for each individual slot, without combining
    # suffix masks or using the implementation's bitset permutations.
    k,s = solver.width,solver.size
    moves = [{v:j for j,v in enumerate(m)} for m in solver.updates]

    def exists(node,c,position):
        item = solver.nodes[node]
        if c not in item.labels or 0 < position < k:
            if all(exists(child,c,moves[0][position]) for child in item.children):
                return True
        if len(item.labels) == 1 and (position == 0) == (c in item.labels):
            if all(exists(child,c,moves[1][position]) for child in item.children):
                return True
        return False

    checked = 0
    for i,item in enumerate(solver.nodes):
        for c in range(s):
            mask = item.suffix.get(c,(1<<s)-1)
            for j in range(s):
                assert bool(mask>>j&1) == exists(i,c,j)
                checked += 1
    return checked


def main():
    small,digest = read("tiny")
    projections = trials = 0
    for case in small["tiny"]:
        slots = len(case["updates"][0])
        results = []
        for chart in permutations(range(slots)):
            out = replay(chart,case["ciphertext"],case["width"],case["updates"])
            if all(len(tape)==len(case["ciphertext"][name]) for name,tape in out.items()) and ties_hold(out,case["ties"]):
                results.append(list(chart))
            trials += 1
        assert results == case["keys"]
        projections += verify_projections(Recovery(case["ciphertext"],case["width"],case["updates"],case["ties"]))
    raw = json.loads((ROOT/"data/corpus.json").read_bytes())
    counts = {p:len(raw["full"][p])-1 for p in raw["names"]}
    assert sum(counts.values()) == 1027
    physical = 0
    digests = {"tiny":digest}
    record = {}
    for i in ("0","1"):
        case,digest = read(i)
        digests[i] = digest
        q,updates = case["key"],case["updates"]
        assert sorted(q) == list(range(83)) and all(sorted(m)==list(range(83)) for m in updates)
        assert all(h not in updates[h == 0][:37] for h in range(37))
        tapes = replay(q,case["ciphertext"],37,updates)
        assert {name:len(row) for name,row in tapes.items()} == counts
        assert tapes == case["tapes"] and ties_hold(tapes,case["ties"])
        assert sum(counts[p] for p in case["fit"]) == case["supplied"]["peak"] == case["training_cells"] == 785
        assert sum(counts[p] for p in case["reserve"]) == 242
        assert set(case["fit"]).isdisjoint(case["reserve"]) and set(case["fit"]+case["reserve"]) == set(counts)
        physical += sum(counts.values())
        if fit := case["fit_result"]:
            chart = fit["chart"]
            assert sha(bytes(chart)) == fit["chart_sha256"]
            predicted = replay(chart,case["ciphertext"],37,updates)
            assert all(len(predicted[p]) == counts[p] for p in case["fit"]) and ties_hold(predicted,case["ties"])
            matches = {p:[len(predicted[p]),sum(a == b for a,b in zip(predicted[p],tapes[p]))] for p in case["reserve"]}
            assert fit["reserve"] == matches
            assert case["passes"] == (chart == q and all(matches[p] == [counts[p]]*2 for p in case["reserve"]))
        else:
            assert not case["passes"]
        record[i] = dict(blind=case["blind"],passed=case["passes"],seconds=case["seconds"])
    receipt = dict(status="PASS",result_hashes=digests,audit_code_sha256=sha(Path(__file__).read_bytes()),
                   tiny_decks=trials,projection_checks=projections,physical_cells=physical,results=record)
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt)


if __name__ == "__main__":
    main()
