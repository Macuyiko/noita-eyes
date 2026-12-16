import hashlib
import itertools
import json
import random
import time
from pathlib import Path

from pysat.solvers import Solver

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = HERE.parent / "naugam_reference_solver"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2) + "\n")


def add_guards(schema, known, source):
    n, d, s, k = schema["parameter"]
    assert d
    clauses = []
    values = bytearray(known)

    def variable(value):
        result = len(values)
        values.append(bool(value))
        return result

    false = variable(False)
    clauses.append([-false])
    reference = schema["reference"]
    prefixes = {tuple(item["prefix"]): path for item, path in zip(reference["selected"], reference["paths"])}
    traces = []
    for panel, row in enumerate(schema["rows"]):
        path = schema["paths"][panel]
        horizon = max((len(prefix) for prefix in prefixes if tuple(row[1:1 + len(prefix)]) == prefix), default=0)
        if not horizon:
            continue
        first = schema["heads"][path[0]]
        actual = source["key"][:]
        reference_deck = actual[-s:] + actual[:-s] if s else actual[:]
        nonce = actual.index(row[0])
        partner = (nonce + d) % n
        actual[nonce], actual[partner] = actual[partner], actual[nonce]
        actual = actual[-s:] + actual[:-s] if s else actual
        mask = []
        for q in range(n):
            before = (q - s) % n
            a, b = first[before], first[(before - d) % n]
            flag = variable(values[a] or values[b])
            clauses.extend([[-a, flag], [-b, flag], [a, b, -flag]])
            mask.append(flag)
        for raw in range(1, horizon + 1):
            assert all(values[v] or a == b for v, a, b in zip(mask, actual, reference_deck))
            ref_edge = prefixes[tuple(row[1:raw + 1])][-1]
            ah = schema["heads"][path[raw]]
            bh = reference["heads"][ref_edge]
            for q, (a, b) in enumerate(zip(ah, bh)):
                clauses.extend([[mask[q], -a, b], [mask[q], a, -b]])
            ha, hb = actual.index(row[raw]), reference_deck.index(row[raw])
            assert ha == source["words"][panel][raw]
            traces.append(dict(panel=panel, raw=raw, possible_difference=[q for q, v in enumerate(mask) if values[v]], actual_head=ha, reference_head=hb))
            if raw == horizon:
                break
            ah = ah + [false] * (n - k)
            bh = bh + [false] * (n - k)
            new = [None] * n
            for q in range(n):
                prev, nxt = (q - d) % n, (q + d) % n
                modes_a = [([ah[q]], nxt), ([ah[prev]], prev), ([-ah[q], -ah[prev]], q)]
                modes_b = [([bh[q]], nxt), ([bh[prev]], prev), ([-bh[q], -bh[prev]], q)]
                def origin(head):
                    return nxt if q == head else prev if q == (head + d) % n else q
                qa, qb = origin(ha), origin(hb)
                flag = variable(qa != qb or values[mask[qa]])
                new[(q + s) % n] = flag
                for (left, left_source), (right, right_source) in itertools.product(modes_a, modes_b):
                    disabled = [-v for v in left + right]
                    if left_source != right_source:
                        clauses.append(disabled + [flag])
                    else:
                        old = mask[left_source]
                        clauses.extend([disabled + [-old, flag], disabled + [old, -flag]])
            mask = new
            for deck, h in [(actual, ha), (reference_deck, hb)]:
                j = (h + d) % n
                deck[h], deck[j] = deck[j], deck[h]
                if s:
                    deck[:] = deck[-s:] + deck[:-s]
    assert all(any(bool(values[abs(v)]) == (v > 0) for v in clause) for clause in clauses)
    return clauses, values, traces


def probes(schema, key):
    rng = random.Random(917000)
    for order in range(8):
        slots = rng.sample(range(83), 83)
        for size in [0, 8, 16, 32, 48, 64]:
            for damaged in range(2 if size else 1):
                cards = [key[q] for q in slots[:size]]
                if damaged:
                    cards[0], cards[1] = cards[1], cards[0]
                assumptions = [
                    v if card >> bit & 1 else -v
                    for q, card in zip(slots, cards)
                    for bit, v in enumerate(schema["root"][q])
                ]
                yield dict(order=order, size=size, damaged=bool(damaged), assumptions=assumptions)


def arm(schema, extra, questions, root, heads):
    start = time.perf_counter()
    with Solver(name="g4") as solver, (BASE / "control.cnf").open() as stream:
        next(stream)
        for index, line in enumerate(stream, 1):
            clause = list(map(int, line.split()))
            assert clause.pop() == 0
            solver.add_clause(clause)
            if index % 100000 == 0 and time.perf_counter() - start > 180:
                raise TimeoutError("CNF load budget")
        assert index == schema["clauses"]
        solver.append_formula(extra)
        results = []
        for question in questions:
            valid, assigned = solver.propagate(assumptions=question["assumptions"])
            assigned = set(assigned)
            if valid:
                assert all(-v not in assigned for v in question["assumptions"])
                assigned.update(question["assumptions"])
            results.append(dict(conflict=not valid, root=sorted(v for v in assigned if abs(v) in root),
                                heads=sorted(v for v in assigned if abs(v) in heads)))
            if time.perf_counter() - start > 180:
                raise TimeoutError("Propagation budget")
    return dict(seconds=time.perf_counter() - start, probes=results)


def main():
    assert not (HERE / "result.json").exists()
    corpus_path = ROOT / "data/corpus.json"
    corpus = json.loads(corpus_path.read_bytes())
    assert sum(len(corpus["full"][name]) for name in corpus["names"]) == 1036
    src = json.loads((BASE / "source.json").read_bytes())
    schema = json.loads((BASE / "control_schema.json").read_bytes())
    assert schema["rows"] == src["rows"] and sum(map(len, src["rows"])) == 1036
    assert sha(BASE / "control.cnf") == schema["cnf_sha256"]
    old = (BASE / "control_known.bin").read_bytes()
    assert len(old) == schema["variables"] + 1
    extra, values, traces = add_guards(schema, old, src)
    (HERE / "extra.cnf").write_text("".join(" ".join(map(str, c)) + " 0\n" for c in extra))
    (HERE / "known.bin").write_bytes(values)
    save("traces.json", traces)
    questions = list(probes(schema, src["key"]))
    assert len(questions) == 88
    save("probes.json", questions)
    root = set(sum(schema["root"], []))
    heads = {v for group in schema["heads"] + schema["reference"]["heads"] for v in group}
    results = []
    for clauses in [[], extra]:
        print("Starting propagation arm", len(results), flush=True)
        results.append(arm(schema, clauses, questions, root, heads))
    paths = [corpus_path, HERE / "PLAN.md", HERE / "run.py", HERE / "extra.cnf", HERE / "known.bin",
             HERE / "traces.json", HERE / "probes.json"] + [
                 BASE / name for name in ["source.json", "control_schema.json", "control.cnf", "control_known.bin"]]
    save("result.json", dict(arms=results, added_clauses=len(extra), added_variables=len(values) - len(old),
         source_key_sha256=hashlib.sha256(bytes(src["key"])).hexdigest(),
         source_inputs_sha256=hashlib.sha256(bytes(itertools.chain.from_iterable(src["words"]))).hexdigest(),
         hashes={p.relative_to(ROOT).as_posix(): sha(p) for p in paths}, actual_fitted=False))


if __name__ == "__main__":
    main()
