import hashlib
import itertools
import json
import random
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83


def count_paths(root, chart, width):
    def traverse(branch):
        joint = [1] * Q
        for symbol, sub in branch.items():
            after = traverse(sub) if sub else None
            possibilities = [0] * Q
            for p in range(width):
                x = (chart[symbol] - p) % Q
                possibilities[x] = sum(after[(x + s) % Q] for s in range(width, Q - width + 1)) if sub else 1
            joint = [left * right for left, right in zip(joint, possibilities)]
        return joint

    return sum(traverse(root))


def verify(rows, witness):
    chart = witness["chart"]
    assert sorted(chart) == list(range(Q))
    replay = witness["replay"]
    width = replay["width"]
    assert replay["scale"] == 1 and replay["first"] == width and replay["last"] == Q - width
    assert len(rows) == len(replay["selectors"]) == len(replay["steps"])
    seen = {}
    trie = {}
    # Build one reversible controller. States name plaintext prefixes.
    # The specified edge for an input step extends to a permutation
    # because its targets are distinct and no source/input conflicts.
    operations = [dict() for _ in range(width)]
    targets = [set() for _ in range(width)]
    for row, selectors, steps in zip(rows, replay["selectors"], replay["steps"]):
        state = replay["root_state"]
        prefix = ()
        node = trie
        assert len(row) == len(selectors) == len(steps)
        for symbol, p, step in zip(row, selectors, steps):
            assert 0 <= p < width and width <= step <= Q - width
            assert chart[symbol] == (state + p) % Q
            node = node.setdefault(symbol, {})
            dest = prefix + (p,)
            assert seen.setdefault(dest, (state, symbol)) == (state, symbol)
            previous = operations[p].get(prefix)
            if previous is None:
                assert dest not in targets[p]
                targets[p].add(dest)
                operations[p][prefix] = (dest, step)
            else:
                assert previous == (dest, step)
            state = (state + step) % Q
            prefix = dest
    state_set = set(seen) | {()}
    for op, used in zip(operations, targets):
        # Pair unused sources and unused destinations for total bijections.
        for start, end in zip(sorted(state_set - op.keys()), sorted(state_set - used)):
            op[start] = (end, width)
        assert set(op) == {dest for dest, _ in op.values()} == state_set
    inverses = [{dest: (start, step) for start, (dest, step) in op.items()} for op in operations]
    for row, message in zip(rows, replay["selectors"]):
        x = replay["root_state"]
        history = ()
        for output, expected in zip(row, message):
            p = (chart[output] - x) % Q
            assert p == expected
            after, step = operations[p][history]
            assert inverses[p][after] == (history, step)
            x = (x + step) % Q
            history = after

    # Lower bound uses only the distinct next outputs at a common state.
    todo = [trie]
    max_fork = 0
    while todo:
        level = todo.pop()
        max_fork = max(max_fork, len(level))
        todo.extend(level.values())
    assert width == max_fork
    return {"controller_states": len(state_set), "minimum_width": max_fork,
            "distinct_plaintexts_for_chart": str(count_paths(trie, chart, width))}


def check_count():
    rng = random.Random(1077)
    for _ in range(64):
        rows = [(0, 1, 2), (0, 1, 3), (0, 4, 2)]
        chart = rng.sample(range(Q), 5)
        root = {}
        prefixes = {row[:length] for row in rows for length in range(1, len(row) + 1)}
        keys = sorted(prefixes)
        for row in rows:
            node = root
            for symbol in row:
                node = node.setdefault(symbol, {})
        expected = 0
        for selections in itertools.product(range(3), repeat=len(keys)):
            x = {path: (chart[path[-1]] - choice) % Q for path, choice in zip(keys, selections)}
            next_position = {}
            for path, anchor in x.items():
                if next_position.setdefault(path[:-1], anchor) != anchor:
                    break
                if len(path) > 1 and not 3 <= (anchor - x[path[:-1]]) % Q <= Q - 3:
                    break
            else:
                expected += 1
        assert expected == count_paths(root, chart, 3)


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    data = json.loads(raw)
    full = [data["full"][name] for name in data["names"]]
    source = (HERE / "result.json").read_bytes()
    receipt = json.loads(source)
    assert receipt["corpus_sha256"] == hashlib.sha256(raw).hexdigest()
    assert receipt["source_sha256"] == hashlib.sha256((HERE / "run.py").read_bytes()).hexdigest()
    check_count()
    cases = {}
    for frame, skip in (("ordinary", 0), ("external", 1)):
        rows = [row[skip:] for row in full]
        witness = receipt["frames"][frame]["witness"]
        solved = verify(rows, witness)
        digest = hashlib.sha256(json.dumps(witness, sort_keys=True).encode()).hexdigest()
        cases[frame] = {"key_sha256": digest, **solved}
        print(frame, solved["minimum_width"], solved["controller_states"],
              len(solved["distinct_plaintexts_for_chart"]), "digits of plaintext ambiguity")
    result = {"source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "corpus_sha256": receipt["corpus_sha256"],
              "witnesses_sha256": hashlib.sha256(source).hexdigest(),
              "coordinates": "zero-based, header-inclusive, half-open", "small_count_oracles": 64, "cases": cases}
    (HERE / "audit.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
