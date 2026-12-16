from collections import defaultdict
import hashlib
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FILES = ["data/corpus.json", "experiments/xgak_policy_closure/result.json",
         "experiments/eye_weight_drift/PLAN.md", "experiments/eye_weight_drift/run.py"]
MOD = 83


def basis_for(rows):
    basis = {}
    for index, original in enumerate(rows):
        vector = dict(original)
        weights = {index: 1}
        while vector:
            pivot = min(vector)
            if pivot not in basis:
                inverse = pow(vector[pivot], -1, MOD)
                basis[pivot] = ({i: v * inverse % MOD for i, v in vector.items()},
                                {i: v * inverse % MOD for i, v in weights.items()})
                break
            row, previous = basis[pivot]
            factor = vector[pivot]
            subtract(vector, row, factor)
            subtract(weights, previous, factor)
    return basis


def subtract(target, source, factor):
    for i, v in source.items():
        value = (target.get(i, 0) - factor * v) % MOD
        if value:
            target[i] = value
        else:
            target.pop(i, None)


def equation(a, b):
    result = dict(a)
    subtract(result, b, 1)
    return result


def forced(vector, basis):
    vector = dict(vector)
    used = {}
    while vector:
        pivot = min(vector)
        if pivot not in basis:
            return None
        row, weights = basis[pivot]
        factor = vector[pivot]
        subtract(vector, row, factor)
        subtract(used, weights, -factor)
    return used


def compile_rows(rows, groups, shared, first_only):
    decks = list(range(1 if shared else len(rows)))
    states = {}
    for deck, (n, row) in enumerate(rows.items()):
        counts = {}
        seen = set()
        phase = 0
        for t, v in enumerate(row[1:], 1):
            if not first_only or v not in seen:
                slot = (0 if shared else deck) * MOD + v
                states[n, t] = (phase, {**counts, slot: 1})
            weight = len(decks) * MOD + phase * MOD + v
            counts[weight] = (counts.get(weight, 0) + 1) % MOD
            if not counts[weight]:
                del counts[weight]
            phase ^= v == 27
            seen.add(v)
    data = []
    for group in groups:
        buckets = defaultdict(list)
        for n, t in group:
            cell = (n, t + 1)
            if cell in states:
                buckets[states[cell][0]].append(cell)
        for bucket in buckets.values():
            for b in bucket[1:]:
                a = bucket[0]
                data.append((a, b, equation(states[a][1], states[b][1])))
    return decks, data


def find_collision(decks, data, basis):
    for deck in decks:
        for a, b in itertools.combinations(range(MOD), 2):
            vector = {deck * MOD + a: 1, deck * MOD + b: MOD - 1}
            proof = forced(vector, basis)
            if proof is not None:
                replay = {}
                for index, weight in proof.items():
                    subtract(replay, data[index][2], -weight)
                assert replay == vector
                return dict(deck=deck, cards=[a,b], proof=proof)
    return None


def main():
    assert forced({0: 1, 1: 82}, basis_for([{0: 1, 1: 82}])) == {0: 1}
    assert forced({0: 1, 1: 82}, basis_for([{0: 1, 1: 82, 2: 3}])) is None
    toy = {"a":[0,27,5,1], "b":[0,5,27,1]}
    _, data = compile_rows(toy, [[("a",2),("b",2)]], True, True)
    assert data[0][2] == {88: 82, 171: 1}
    corpus, policy = [json.loads((ROOT / p).read_bytes()) for p in FILES[:2]]
    rows = {n:corpus["full"][n] for n in corpus["names"]}
    assert sum(map(len,rows.values())) == 1036
    cases = {}
    for p in policy["policies"]:
        if p["name"] not in ("full139","P4","P4_data"):
            continue
        for shared, first_only in itertools.product((True,False), repeat=2):
            decks,data = compile_rows(rows,p["groups"],shared,first_only)
            basis = basis_for([v for _,_,v in data])
            witness = find_collision(decks,data,basis)
            key = f"{p['name']}_{shared}_{first_only}"
            cases[key] = dict(rank=len(basis), equations=len(data), witness=witness,
                              cells=[[a,b] for a,b,_ in data])
            print(key,len(data),len(basis), None if witness is None else witness["cards"], flush=True)
    hashes = {p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in FILES}
    (HERE/"result.json").write_text(json.dumps(dict(hashes=hashes,cases=cases))+"\n")


if __name__ == "__main__":
    main()
