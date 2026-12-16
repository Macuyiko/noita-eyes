import hashlib
import itertools
import json
import math
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "data" / "corpus.json"


def distribution(frequencies, first, chosen):
    needed = Counter(frequencies[label] for label in chosen)
    by_frequency = defaultdict(list)
    for label, frequency in frequencies.items():
        by_frequency[frequency].append(first[label])
    combined = Counter({0: 1})
    expected = 1
    for frequency, size in sorted(needed.items()):
        values = by_frequency[frequency]
        expected *= math.comb(len(values), size)
        partial = [Counter() for _ in range(size + 1)]
        partial[0][0] = 1
        for value in values:
            for count in range(size, 0, -1):
                for score, weight in partial[count - 1].items():
                    partial[count][score + value] += weight
        merged = Counter()
        for left, left_weight in combined.items():
            for right, right_weight in partial[size].items():
                merged[left + right] += left_weight * right_weight
        combined = merged
    assert sum(combined.values()) == expected
    return combined


def main():
    frequencies = dict(enumerate([2, 2, 2, 3, 3]))
    first = dict(enumerate([1, 4, 8, 2, 9]))
    toy = distribution(frequencies, first, [1, 2, 4])
    assert toy == Counter(
        first[a] + first[b] + first[c]
        for a, b in itertools.combinations(range(3), 2)
        for c in (3, 4)
    )
    assert max(toy) == 21 and toy[21] == 1

    corpus = json.loads(SOURCE.read_bytes())
    panels = [corpus["full"][name] for name in corpus["names"]]
    assert list(map(len, panels)) == [99, 103, 118, 102, 137, 124, 119, 120, 114]
    chosen = [panel[0] for panel in panels]
    assert len(set(chosen)) == 9
    frequencies = Counter({label: 0 for label in range(83)})
    first = dict.fromkeys(range(83), 138)
    for panel in panels:
        for position, label in enumerate(panel[1:], start=1):
            frequencies[label] += 1
            first[label] = min(first[label], position)
    counts = distribution(frequencies, first, chosen)
    observed = sum(first[label] for label in chosen)
    result = {
        "coordinates": corpus["coordinates"],
        "cells": sum(map(len, panels)),
        "opening_labels": chosen,
        "first_body_positions": [first[label] for label in chosen],
        "body_frequencies": [frequencies[label] for label in chosen],
        "observed_score": observed,
        "total": sum(counts.values()),
        "higher": sum(weight for score, weight in counts.items() if score > observed),
        "equal": counts[observed],
        "distribution": dict(sorted(counts.items())),
        "sha256": {
            path.name: hashlib.sha256(path.read_bytes()).hexdigest()
            for path in (SOURCE, Path(__file__), HERE / "PLAN.md")
        },
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print({key: value for key, value in result.items() if key not in ("distribution", "sha256")})


if __name__ == "__main__":
    main()
