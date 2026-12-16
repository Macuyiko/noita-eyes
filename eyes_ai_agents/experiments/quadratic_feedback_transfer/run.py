"""Freeze five-panel candidates, rank their transfer, and reserve two panels."""

import hashlib
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.quadratic_feedback_bigrams import run as base


SHORTLIST = 32
PLANTS = (
    ((11, 26, 59, 31), 110610),
    ((68, 51, 58, 22), 110611),
    ((52, 29, 9, 38), 110612),
    ((6, 63, 39, 13), 110613),
)
LABEL_SEEDS = (110690, 110691, 110692)


def groups(rows):
    seen = set()
    output = [[], [], []]
    for panel, row in enumerate(rows):
        current = output[0 if panel < 5 else 1 if panel < 7 else 2]
        for stop in range(4, len(row)+1):
            path = tuple(row[:stop])
            if path not in seen:
                seen.add(path)
                current.append((panel, stop-4))
    return output


def counts(rows, codes, positions):
    bigrams = Counter()
    quads = Counter()
    for panel, first in positions:
        quads[tuple(rows[panel][first:first+4])] += 1
        bigrams[tuple(codes[panel][first:first+2])] += 1
    return bigrams, quads


def dot(left, right):
    return sum(n*right[key] for key, n in left.items())


def transfer(rows, candidates):
    stages = groups(rows)
    shortlist = []
    for *key, training_score in candidates:
        codes = base.decode(rows, key)
        found, validation, _ = [counts(rows, codes, g) for g in stages]
        score = dot(found[0], validation[0]) - dot(found[1], validation[1])
        shortlist.append(dict(key=key, discovery=training_score, validation=score))
    shortlist.sort(key=lambda c: (-c["validation"], -c["discovery"], c["key"]))
    winner = shortlist[0]["key"]
    decoded = base.decode(rows, winner)
    found, validation, test = [counts(rows, decoded, g) for g in stages]
    test_score = dot(found[0]+validation[0], test[0])-dot(found[1]+validation[1], test[1])
    return dict(shortlist=shortlist, reserve_score=test_score, stage_edges=list(map(len, stages)),
                unique=shortlist[0]["validation"] > shortlist[1]["validation"])


def try_rows(rows):
    ranked = base.rank(rows[:5])["by_chart"]
    candidates = ranked[:SHORTLIST]
    # Eight per chart can truncate a global list. Refuse that approximation.
    boundary = candidates[-1][-1]
    per_chart = Counter(item[0] for item in ranked if item[-1] >= boundary)
    assert max(per_chart.values()) < 8, "global shortlist needs deeper per-chart enumeration"
    return transfer(rows, candidates)


def main():
    corpus = ROOT/"data/corpus.json"
    raw = corpus.read_bytes()
    actual = list(json.loads(raw)["full"].values())
    assert sum(map(len, actual)) == 1036
    prose = base.PROSE.read_bytes()
    text = re.sub("[^a-z ]+", " ", prose.decode("utf-8").lower())
    # Fixed budget: one complete 84-chart grid per case. Four fresh plants first.
    # If all pass, two exposed header frames and three alphabet-renamed controls
    # per frame get exactly the same budget. A target lead must beat all three
    # frozen reserve scores in the frame and have a unique validation winner.
    # Such a lead is descriptive and needs further independent validation.
    plants = []
    for key, seed in PLANTS:
        plant = base.plant(text, actual, list(key), seed, True)
        fitted = try_rows(plant["rows"])
        winner = fitted["shortlist"][0]["key"]
        exact = base.decode(plant["rows"][-2:], winner) == plant["codes"][-2:]
        rank = next((i for i, k in enumerate(fitted["shortlist"], 1)
                     if k["key"] == list(key)), None)
        correct = fitted["unique"] and winner == list(key) and exact
        plant.update(fitted=fitted, correct=correct, rank=rank, reserve_exact=exact)
        plants.append(plant)
        print("plant", seed, rank, correct, fitted["shortlist"][0], fitted["reserve_score"], flush=True)
    gate = all(plant["correct"] for plant in plants)
    target = {}
    if gate:
        for offset, frame in enumerate(base.MODES):
            batch = {"eyes": [row[offset:] for row in actual]}
            for seed in LABEL_SEEDS:
                labels = random.Random(seed).sample(range(83), 83)
                batch[str(seed)] = [[labels[x] for x in row] for row in batch["eyes"]]
            target[frame] = {}
            for name, rows in batch.items():
                fitted = try_rows(rows)
                target[frame][name] = fitted
                print(frame, name, fitted["shortlist"][0], fitted["reserve_score"], flush=True)
    hashes = {name: hashlib.sha256(path.read_bytes()).hexdigest()
              for name, path in dict(corpus=corpus, prose=base.PROSE,
                                     runner=Path(__file__), base=Path(base.__file__),
                                     scorer=base.HERE/"score.cpp", binary=base.HERE/"score").items()}
    report = dict(plants=plants, gate=gate, target=target, hashes=hashes,
                  controls=LABEL_SEEDS, prior_target_exposure=True,
                  coordinates="zero-based header-inclusive; two primers per frame",
                  stage_panels=[list(range(5)), [5, 6], [7, 8]],
                  key_sha256={str(plant["seed"]): base.sha(bytes(plant["key"])) for plant in plants})
    (HERE/"result.json").write_text(json.dumps(report, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
