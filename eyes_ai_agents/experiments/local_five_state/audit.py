"""Independent finite-relation replay and count audit."""
import hashlib
import json
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def measure(table, rows):
    assert all(0 <= x < 83 and 0 <= s < 5 and 0 <= t < 5 for x, s, t in table)
    graph = defaultdict(dict)
    for x, s, t in table:
        assert s not in graph[x]
        graph[x][s] = t
    assert all(not (set(move) & set(move.values())) for move in graph.values())

    def accepts(word):
        for start in range(5):
            state = start
            for x in word:
                if state not in graph[x]:
                    break
                state = graph[x][state]
            else:
                return True
        return False

    metrics = {"panels": sum(accepts(row) for row in rows)}
    for length in range(2, 6):
        seen = set()
        for row in rows:
            seen.update(zip(*[row[shift:] for shift in range(length)]))
        metrics[str(length)] = [sum(accepts(seq) for seq in seen), len(seen)]
    return metrics


def verify_plant(source, names):
    rows = source["full"]
    key = source["key"]
    assert all(len(palette) == len(set(palette)) == 37 for palette in key["readout"])
    assert all(sorted(move) == list(range(5)) for move in key["permutations"])
    table = []
    for state, ct in product(range(5), range(37)):
        x, t = key["readout"][state][ct], key["permutations"][ct][state]
        table.append([x, state, t])
    for name in names:
        seen = []
        s = 0
        for c, x in zip(source["codes"][name], rows[name], strict=True):
            assert key["readout"][s][c] == x
            seen.append(s)
            s = key["permutations"][c][s]
        for c, old in zip(reversed(source["codes"][name]), reversed(seen), strict=True):
            s = key["permutations"][c].index(s)
            assert s == old
        assert s == 0
    assert measure(table, [rows[name] for name in names])["panels"] == len(names)


def main():
    raw_result = (HERE / "result.json").read_bytes()
    result = json.loads(raw_result)
    corpus = ROOT / "data/corpus.json"
    sources = ROOT / "experiments/five_state_raw/covered_inputs.json"
    shuffles = ROOT / "experiments/clock_adjacent_palettes/result.json"
    for p in (corpus, sources, shuffles, HERE / "run.py"):
        assert result["hashes"][p.name] == sha(p.read_bytes())
    data = json.loads(corpus.read_bytes())
    names = data["names"]
    cases = result["cases"]
    assert cases["eyes-0"] == [data["full"][n] for n in names]
    assert cases["eyes-1"] == [row[1:] for row in cases["eyes-0"]]
    assert [len(p) for p in cases["eyes-0"]] == [99, 103, 118, 102, 137, 124, 119, 120, 114]
    assert cases["shuffle"] == json.loads(shuffles.read_bytes())["cases"]["euler-0-112701"]["rows"]
    for a, b in zip(cases["eyes-0"], cases["shuffle"], strict=True):
        assert len(a) == len(b)
        assert a[:3] == b[:3] and a[-1] == b[-1]
        assert Counter(zip(a, a[1:])) == Counter(zip(b, b[1:]))
    source = json.loads(sources.read_bytes())["source0"]
    assert cases["plant"] == [source["full"][n] for n in names]
    verify_plant(source, names)
    references = {}
    for name, solver in result["results"].items():
        case, split, length = name.rsplit("-", 2)
        length = int(length)
        rows = cases[case]
        fitted, reserve = (rows[:7], rows[7:]) if split == "train" else (rows, [])
        needed = set()
        for row in fitted:
            needed.update(zip(*[row[shift:] for shift in range(length)]))
        assert len(needed) == solver["factors"]
        if case == "plant":
            assert solver["pinned"] is True
        if solver["status"] == "SAT":
            table = solver["table"]
            assert sha(bytes(x for e in table for x in e)) == solver["table_sha256"]
            assert solver["fitted"] == measure(table, fitted)
            assert solver["reserve"] == measure(table, reserve)
            assert solver["fitted"][str(length)] == [len(needed), len(needed)]
        elif solver["status"] == "UNSAT":
            proof = (HERE / f"{name}.proof.log").read_bytes()
            assert b"s VERIFIED" in proof
            references[name] = {p.name: sha(p.read_bytes()) for p in
                                (HERE / f"{name}.cnf", HERE / f"{name}.drat", HERE / f"{name}.proof.log")}
        else:
            assert solver["status"] == "UNKNOWN"

    # Exhaust the shape of each single output-conditioned transition. At
    # five states, three sources force a reverse collision, four force three.
    minimum = {}
    for dest in product(range(-1, 5), repeat=5):
        domain = {s for s, t in enumerate(dest) if t >= 0}
        image = set(dest) - {-1}
        if domain & image:
            continue
        d = len(domain)
        loss = d - len(image)
        minimum[d] = min(loss, minimum.get(d, 5))
    assert minimum == {0: 0, 1: 0, 2: 0, 3: 1, 4: 3}
    assert 5 * 37 - 83 * 2 == 19
    fixture_bytes = (HERE / "capacity.json").read_bytes()
    fixture = json.loads(fixture_bytes)
    readout, moves = fixture["readout"], fixture["permutations"]
    assert all(len(r) == len(set(r)) == 37 for r in readout)
    assert len(moves) == 37 and all(sorted(move) == list(range(5)) for move in moves)
    literal = {(readout[s][i], s, move[s]) for i, move in enumerate(moves) for s in range(5)}
    assert literal == set(map(tuple, fixture["table"])) and len(literal) == 185
    output_dest = {(x, t) for x, _, t in literal}
    assert len(literal) - len(output_dest) == 19
    assert {x for x, _, _ in literal} == set(range(83))
    checked = 0
    for s, a, b in product(range(5), range(37), range(37)):
        t = moves[a][s]
        assert readout[s][a] != readout[t][b]
        assert moves[a].index(t) == s
        checked += 1
    receipt = dict(status="PASS", result_sha256=sha(raw_result),
                   audit_sha256=sha(Path(__file__).read_bytes()), proofs=references,
                   statuses=dict(Counter(x["status"] for x in result["results"].values())),
                   five_state_local_reverse_loss=minimum,
                   capacity_fixture_sha256=sha(fixture_bytes),
                   capacity_source_sha256=sha((HERE / "capacity.py").read_bytes()),
                   capacity_adjacent_inputs_checked=checked)
    (HERE / "audit.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
