import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def contains(mask, position):
    return bool(mask & (1 << position))


def mechanics(h):
    partner = (h + 33) % N
    slots = list(range(N))
    slots[h], slots[partner] = slots[partner], slots[h]
    forward = [(x + 8) % N for x in slots]
    inverse = [forward.index(q) for q in range(N)]
    return forward, inverse


def verify_panel(row, layers, saved, motors):
    possible = [set() for _ in row]
    raw_relations = []
    for t, (a, b) in enumerate(zip(row, row[1:])):
        left, middle, right = layers[t:t+3]
        critical = []
        for c in range(N):
            if c in (a, b):
                continue
            starts = [p for p in range(N) if contains(left[c], p)]
            untouched = sum(contains(middle[c], (p + 8) % N) and
                            contains(right[c], (p + 16) % N) for p in starts)
            if untouched < 5:
                critical.append((starts, middle[c], right[c]))
        cap = 83 if t == 0 else 41
        assert len(saved["local"][t]) == cap
        relation = []
        for h0 in range(cap):
            move0, inverse0 = motors[h0]
            p1 = move0[h0]
            options = 0
            if contains(left[a], h0) and contains(middle[a], p1):
                for h1 in range(41):
                    if (p1 == h1) != (a == b):
                        continue
                    move1, _ = motors[h1]
                    if not contains(left[b], inverse0[h1]) or not contains(middle[b], h1):
                        continue
                    if not contains(right[a], move1[p1]) or not contains(right[b], move1[h1]):
                        continue
                    if any(not any(p != h0 and move0[p] != h1 and contains(m, move0[p]) and
                                       contains(r, move1[move0[p]]) for p in starts)
                           for starts, m, r in critical):
                        continue
                    options |= 1 << h1
                    possible[t].add(h0)
                    possible[t+1].add(h1)
            relation.append(options)
        assert relation == saved["local"][t]
        raw_relations.append(relation)
    for t, rel in enumerate(raw_relations):
        own = {h for h, mask in enumerate(rel) if mask}
        next_set = {h for h in range(41) if any(contains(mask, h) for mask in rel)}
        if t:
            incoming = {h for h in range(41) if any(contains(mask, h) for mask in raw_relations[t-1])}
            assert incoming == own
        if t + 1 == len(row) - 1:
            assert next_set == possible[-1]
    assert saved["chain"] == raw_relations
    binary = sum(((h0 + 41) % N == h1) == (row[t] == row[t+1]) and not contains(masks[h0], h1)
                 for t, masks in enumerate(raw_relations) for h0 in possible[t] for h1 in possible[t+1])
    verified = dict(unary=sum(map(len, possible)), binary_exclusions=binary,
                    surviving_tuples=sum(mask.bit_count() for rel in raw_relations for mask in rel))
    assert verified["binary_exclusions"] == saved["summary"]["binary_exclusions_beyond_unary_and_immediate"]
    assert verified["unary"] == saved["summary"]["unary_after_chain"]
    assert verified["surviving_tuples"] == saved["summary"]["chain_supported"]
    return verified


def main():
    result = read(HERE / "result.json")
    for name, digest in result["hashes"].items():
        assert sha(ROOT / name) == digest
    earlier = read(HERE.parent / "naugam_layer_matching/result.json")
    corpus = read(ROOT / "data/corpus.json")
    datasets = [read(ROOT / f"experiments/naugam_frequency_tempering/source{i}.json")["rows"] for i in range(2)]
    datasets.append([corpus["full"][name] for name in corpus["names"]])
    motors = [mechanics(h) for h in range(N)]
    summaries = []
    for rows, before, after in zip(datasets, earlier["outcomes"], result["results"], strict=True):
        panels = [verify_panel(row, layers, saved, motors)
                  for row, layers, saved in zip(rows, before["domains"], after["panels"], strict=True)]
        summary = {k: sum(p[k] for p in panels) for k in panels[0]}
        summaries.append(summary)
        print(summary, flush=True)
    audit = dict(status="PASS", summaries=summaries, result_sha256=sha(HERE / "result.json"),
                 checker_sha256=sha(HERE / "check.py"))
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main()
