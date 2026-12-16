"""Literal verification of complete tiny pair-suffix state domains."""

import hashlib
import json
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

from run import HERE, ROOT, PRIOR, PairRecovery


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(case):
    data = (HERE/f"{case}.json").read_bytes()
    item = json.loads(data)
    for p,d in item["hashes"].items():
        assert sha((ROOT/p).read_bytes()) == d
    return item["result"],sha(data)


def verify_literal(case, result):
    rows,updates = case["ciphertext"],case["updates"]
    n,k = len(updates[0]),case["width"]
    pairs = list(combinations(range(n),2))
    engine = PairRecovery(rows,k,updates,case["ties"],pairs)
    assert len(case["keys"]) == result["keys"]

    def possible(node, labels, positions):
        if positions[0] == positions[1]:
            return False
        item = engine.nodes[node]
        for flag in (False,True):
            if flag:
                if len(item.labels) != 1:
                    continue
                if any((q == 0) != (c in item.labels) for c,q in zip(labels,positions,strict=True)):
                    continue
            elif any(c in item.labels and q not in range(1,k) for c,q in zip(labels,positions,strict=True)):
                continue
            moved = tuple(updates[flag].index(q) for q in positions)
            if all(possible(other,labels,moved) for other in item.children):
                return True
        return False

    actual = np.array([[[[possible(t,pair,(x,y)) for y in range(n)] for x in range(n)]
                        for t in range(len(engine.nodes))] for pair in pairs],np.bool_)
    assert sha(actual.tobytes()) == result["projection_sha256"]
    assert np.array_equal(actual,engine.relations)
    return actual.size


def card_replay(key, prior, outcome):
    n = len(key)
    mapping = {x:i for i,x in enumerate(key)}
    inv = [{v:i for i,v in enumerate(u)} for u in prior["updates"]]
    results = {}
    for name,row in prior["ciphertext"].items():
        positions = mapping.copy()
        recovered = []
        for c in row:
            x = positions[c]
            if x >= 37:
                break
            recovered.append(x)
            transformed = inv[x == 0]
            positions = {label:transformed[slot] for label,slot in positions.items()}
        results[name] = recovered
    if outcome["passed"]:
        assert key == prior["key"] and results == prior["tapes"]
    assert all(len(results[n]) == len(prior["tapes"][n]) for n in prior["fit"])
    if outcome["found"]:
        assert outcome["reserve"] == {p:sum(a == b for a,b in zip(results[p],prior["tapes"][p]))
                                       for p in prior["reserve"]}
    return results


def main():
    from numba import set_num_threads
    set_num_threads(8)
    summary, sha0 = read("tiny")
    old = json.loads((PRIOR/"tiny.json").read_bytes())
    states = sum(verify_literal(a,b) for a,b in zip(old["tiny"],summary,strict=True))
    outcome = {}
    results = {"tiny":sha0}
    for index in ("0","1"):
        result,h = read(index)
        results[index] = h
        prior = json.loads((PRIOR/f"{index}.json").read_bytes())
        assert len(result["pairs"]) == len({tuple(x) for x in result["pairs"]}) == 24
        assert len({x for pair in result["pairs"][:12] for x in pair}) == 24
        rows = {n:prior["ciphertext"][n] for n in prior["fit"]}
        plant = card_replay(prior["key"],prior,dict(passed=True,found=False))
        assert plant == prior["tapes"]
        if result["found"]:
            card_replay(result["found"],prior,result)
        else:
            assert result["diagnostics"]["stop"] in ("node_cap","time_cap")
        outcome[index] = dict(before=prior["blind"],after=result["diagnostics"],gate=result["passed"])
    receipt = dict(status="PASS",audit_code_sha256=sha(Path(__file__).read_bytes()),records=results,
                   tiny_pair_states=states,outcomes=outcome)
    (HERE/"audit.json").write_text(json.dumps(receipt,indent=2),encoding="utf-8")
    print(receipt)


if __name__ == "__main__":
    main()
