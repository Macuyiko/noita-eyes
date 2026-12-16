"""Independently check pinned-rank domains with literal modular replay."""

import hashlib
import json
import random
from itertools import permutations
from pathlib import Path

import numpy as np

from run import trial, visit

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
P = 83


def digest(data):
    return hashlib.sha256(data).hexdigest()


def filter_events(events, labels):
    return [e for e in events if set(e[:3]) <= labels]


def table(chart, events):
    seen = {}
    for a, b, c, char in events:
        x, y, z = chart[a], chart[b], chart[c]
        code = (z-y)*pow((y-x) % P, P-2, P) % P
        if seen.setdefault(code, char) != char:
            return None
    return seen


def domains(chart, events):
    known = {x for x, rank in enumerate(chart) if rank >= 0}
    fixed = filter_events(events, known)
    if table(chart, fixed) is None:
        return dict(conflict=True, domains={})
    free = sorted(set(range(P)) - set(chart))
    output = {}
    for x in sorted(set(range(P)) - known):
        edges = filter_events(events, known | {x})
        domain = []
        for r in free:
            chart[x] = r
            if table(chart, edges) is not None:
                domain.append(r)
        chart[x] = -1
        output[str(x)] = domain
    return dict(conflict=False, domains=output)


def events(rows, source):
    values = []
    for row, known in zip(rows, source, strict=True):
        assert len(row) == len(known) + 4
        for i in range(4, len(row)):
            values.append((*row[i-2:i+1], known[i-4]))
    return values


def verified_reserve(chart, training, holdout):
    mapping = table(chart, training)
    assert mapping is not None
    correct = covered = 0
    for a, b, c, char in holdout:
        code = (chart[c]-chart[b])*pow((chart[b]-chart[a]) % P, -1, P) % P
        meaning = mapping.get(code)
        covered += meaning is not None
        correct += meaning == char
    return dict(covered=covered, correct=correct,
                chart_sha256=digest(bytes(chart)),
                train_table_sha256=digest(json.dumps(sorted(mapping.items())).encode()))


def main():
    raw = (HERE/"result.json").read_bytes()
    result = json.loads(raw)
    for name, expected in result["hashes"].items():
        assert digest((ROOT/name).read_bytes()) == expected
    assert result["cap"] == 20_000
    sources = json.loads((HERE.parent/"relative_ratio_profile/result.json").read_bytes())
    assert list(result["results"]) == list(sources["fixtures"])
    checked = tiny = checked_full_charts = 0
    summary = {n: dict(nodes=[], decoy_conflict=0, decoy_empty=0, decoy_open=0, reduction=[])
               for n in (24, 32, 40, 48)}
    for j, (key, fixture) in enumerate(sources["fixtures"].items()):
        truth = sources["results"][key]["truth"]
        train = sorted(set(events(fixture["rows"][:7], fixture["text"][:7])))
        held = events(fixture["rows"][7:], fixture["text"][7:])
        assert len(result["results"][key]) == 12
        for i, record in enumerate(result["results"][key]):
            count = (24, 32, 40, 48)[i//3]
            seed = 114600+100*j+i%3
            labels = [0, 1, *random.Random(seed).sample(range(2, P), count-2)]
            assert record["count"] == count and record["seed"] == seed and record["labels"] == labels
            partial = [truth[x] if x in labels else -1 for x in range(P)]
            observed = domains(partial, train)
            assert observed == record["root"] and not observed["conflict"]
            checked += 1
            inventory = observed["domains"]
            assert all(truth[int(x)] in vals for x, vals in inventory.items())
            stats = summary[count]
            stats["nodes"].append(record["nodes"])
            stats["reduction"].append(1-sum(map(len, inventory.values()))/(P-count)**2)
            for k, decoy in enumerate(record["decoys"]):
                wrong = partial.copy()
                reordered = [truth[x] for x in labels[2:]]
                random.Random(seed*10+k+count*100).shuffle(reordered)
                for x, v in zip(labels[2:], reordered, strict=True):
                    wrong[x] = v
                assert wrong != partial and decoy == domains(wrong, train)
                checked += 1
                if decoy["conflict"]:
                    stats["decoy_conflict"] += 1
                elif any(not vals for vals in decoy["domains"].values()):
                    stats["decoy_empty"] += 1
                else:
                    stats["decoy_open"] += 1
            assert 0 < record["nodes"] < result["cap"]
            assert record["status"] == "UNIQUE" and record["charts"] == [truth]
            replay = verified_reserve(truth, train, held)
            assert record["reserve"] == [replay]
            checked_full_charts += 1
        alphabet = sorted({x for *_, x in train})
        numeric = np.array([(*abc, alphabet.index(x)) for *abc, x in train], np.int16)
        # A fully exhaustive oracle on reduced instances, including no-solution scars.
        for i in range(8):
            rng = random.Random(114650+j*100+i)
            holes = rng.sample(range(2, P), 5)
            partial = truth.copy()
            fixed = [x for x in range(2, P) if x not in holes]
            if i % 2:
                a, b = rng.sample(fixed, 2)
                partial[a], partial[b] = partial[b], partial[a]
            rankset = [truth[x] for x in holes]
            for x in holes:
                partial[x] = -1
            literal = []
            for seq in permutations(rankset):
                chart = partial.copy()
                for x, rank in zip(holes, seq, strict=True):
                    chart[x] = rank
                if table(chart, train) is not None:
                    literal.append(chart)
            found = np.full((2, P), -1, np.int16)
            counts = np.zeros(2, np.int32)
            visit(np.array(partial, np.int16), numeric, found, counts, 1000)
            assert counts[0] < 1000 and counts[1] < 2
            assert literal == found[:counts[1]].tolist()
            assert len(literal) == 1-i%2
            tiny += 120
    receipt = dict(status="PASS", result_sha256=digest(raw), audit_code_sha256=digest(Path(__file__).read_bytes()),
                   root_domains=checked, literal_small_completions=tiny,
                   full_chart_replays=checked_full_charts, summary=summary)
    (HERE/"audit.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print(json.dumps(receipt))


if __name__ == "__main__":
    main()
