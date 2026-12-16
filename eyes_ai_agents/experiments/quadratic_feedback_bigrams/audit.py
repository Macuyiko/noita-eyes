"""Recalculate the recorded candidate scores from literal decoded streams."""

import hashlib
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


INVERSE = [0] + [next(y for y in range(1, 83) if x*y % 83 == 1)
                 for x in range(1, 83)]


def decode(row, key):
    chart, r, a, b = key
    values = [INVERSE[(x-chart+1) % 83] for x in row] if chart else row
    return [(z-r*x-a*y*y-b*y) % 83 for x, y, z in zip(values, values[1:], values[2:])]


def unique_edges(rows):
    seen = set()
    edges = [[], []]
    for panel, row in enumerate(rows):
        for j in range(4, len(row)+1):
            prefix = tuple(row[:j])
            if prefix not in seen:
                edges[panel >= 7].append((panel, j-4, tuple(row[j-4:j])))
                seen.add(prefix)
    return edges


def collision_counts(decoded, edges):
    decoded_bigrams = Counter(tuple(decoded[panel][i:i+2]) for panel, i, _ in edges)
    raw_quads = Counter(quad for _, _, quad in edges)
    unconditional = sum(n*(n-1)//2 for n in raw_quads.values())
    counted = sum(n*(n-1)//2 for n in decoded_bigrams.values())
    return dict(new_collision_pairs=counted-unconditional,
                literal_collision_pairs=unconditional, total=len(edges),
                repeated=len(edges)-len(decoded_bigrams),
                high_pair_count=max(decoded_bigrams.values(), default=0))


def main():
    source = HERE / "result.json"
    report = json.loads(source.read_bytes())
    files = dict(corpus=HERE.parents[1]/"data/corpus.json",
                 prose=HERE.parent/"english_grimm_source/en_space.txt",
                 native=HERE/"score.cpp", source=HERE/"run.py")
    for name, path in files.items():
        assert sha(path) == report[f"{name}_sha256"]
    assert report["key_count"] == 84 * 82 * 83**2
    checks = []
    for control in report["controls"]:
        rows, key = control["rows"], control["key"]
        assert sum(map(len, rows)) == 1036
        train, reserve = unique_edges(rows)
        ranked = control["rank"]["by_chart"]
        assert ranked == sorted(ranked, key=lambda row: (-row[-1], row[:4]))
        assert Counter(row[0] for row in ranked) == dict.fromkeys(range(84), 8)
        assert len(set(map(tuple, ranked))) == len(ranked)
        for *candidate, score in ranked:
            decoded = [decode(row, candidate) for row in rows]
            assert collision_counts(decoded, train)["new_collision_pairs"] == score
        for finalist, row in zip(control["rank"]["finalists"], ranked):
            candidate = finalist["key"]
            assert candidate == row[:4]
            decoded = [decode(line, candidate) for line in rows]
            assert collision_counts(decoded, train) == finalist["training"]
            assert collision_counts(decoded, reserve) == finalist["reserve"]
        actual = [decode(row, key) for row in rows]
        assert actual == control["codes"]
        best_key = ranked[0][:4]
        assert control["recovered"] == (best_key == key)
        assert control["unique"] == (ranked[0][-1] > ranked[1][-1])
        correct = [decode(row, best_key) for row in rows[-2:]] == actual[-2:]
        assert control["reserve_correct"] == correct
        checks.append(dict(seed=control["seed"], planted_key=key, winning_key=best_key,
                           candidates_checked=len(ranked), winning_score=ranked[0][-1],
                           planted_training=collision_counts(actual, train),
                           planted_reserve=collision_counts(actual, reserve),
                           winner_reserve_correct=correct))
    gate = all(p["recovered"] and p["unique"] and p["reserve_correct"] for p in report["controls"])
    assert report["gate"] == gate == False and not report["results"]
    receipt = dict(status="PASS", result_sha256=sha(source), audit_sha256=sha(Path(__file__)),
                   target_screened=False, controls=checks)
    print(json.dumps(receipt, indent=2))
    (HERE/"audit.json").write_text(json.dumps(receipt, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
