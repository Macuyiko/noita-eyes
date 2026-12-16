import gzip
import hashlib
import itertools
import json
import random
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
N = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


def roots(rows, s, u, v, k):
    active = set(range(k))
    all_slots = set(range(N))
    depart = [((i - v) * pow(u, -1, N)) % N for i in range(N)]
    normal = [(i - s) % N for i in range(N)]
    options = [set(range(N)) for _ in range(N)]
    shared = True
    for row in rows:
        last = {label: i for i, label in enumerate(row)}
        for label, finish in last.items():
            allowed = active
            for current in reversed(row[:finish]):
                if allowed == all_slots and current != label:
                    continue
                slot_zero_allowed = depart[0] in allowed
                if current == label:
                    allowed = {i for i in range(1, k) if normal[i] in allowed}
                    if slot_zero_allowed:
                        allowed.add(0)
                else:
                    allowed = {i for i in all_slots if normal[i] in allowed
                               or (i != 0 and depart[i] in allowed)}
                if not allowed:
                    return 0, 0
            options[label] &= allowed
            shared &= bool(options[label])
    if not shared:
        return 1, 0

    pairing = {}
    for label in sorted(range(N), key=lambda a: len(options[a])):
        pending = [label]
        from_label = {}
        for a in pending:
            for slot in options[a] - from_label.keys():
                from_label[slot] = a
                if slot not in pairing:
                    break
                pending.append(pairing[slot])
            else:
                continue
            break
        else:
            return 1, 1
        reverse = {a: i for i, a in pairing.items()}
        while True:
            a = from_label[slot]
            pairing[slot] = a
            if a == label:
                break
            slot = reverse[a]
    return 1, 2


def replay(plant):
    s, u, v, k = plant["key"]
    assert set(plant["deck"]) == set(range(N))
    for selectors, expected in zip(plant["inputs"], plant["rows"], strict=True):
        locations = {a: i for i, a in enumerate(plant["deck"])}
        for head, output in zip(selectors, expected, strict=True):
            assert locations[output] == head
            if head:
                locations = {a: (i - s) % N for a, i in locations.items()}
            else:
                locations = {a: ((i - v) * pow(u, -1, N)) % N for a, i in locations.items()}
            assert locations[output] >= k
    assert roots(plant["rows"], s, u, v, k) == (1, 2)


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    data = list(json.loads(raw)["full"].values())
    assert sum(map(len, data)) == 1036
    plants = (HERE / "plants.json").read_bytes()
    for plant in json.loads(plants):
        replay(plant)
    rng = random.Random(1092)
    summary = {}
    for framing, rows in [("external", [r[1:] for r in data]), ("ordinary", data)]:
        for width in (None, 27, 37):
            tag = framing if width is None else f"{framing}{width}"
            raw_result = (HERE / f"{tag}.txt.gz").read_bytes()
            available = [tuple(map(int, l.split())) for l in gzip.decompress(raw_result).splitlines()]
            keys = iter(available)
            statuses = Counter()
            strata = {}
            for s, u, v in itertools.product(range(1, N), repeat=3):
                # For a normal update, there is a double exactly when
                # some i in [1,k) lands in [0,k) after translating by -s.
                bad_normal = (s, (1-s) % N or N)
                bad_trigger = ((-v) * pow(u, -1, N)) % N
                kmax = min(*bad_normal, bad_trigger)
                if width is not None and kmax < width:
                    continue
                observed = next(keys)
                assert observed[:4] == (s, u, v, width or kmax)
                _, _, _, k, local, joined = observed
                assert (local, joined) in {(0, 0), (1, 0), (1, 1), (1, 2)}
                statuses[local, joined] += 1
                strata.setdefault((local, joined), []).append(observed)
            assert next(keys, None) is None
            checked = 0
            for category in strata.values():
                for s, u, v, k, local, joined in rng.sample(category, min(4, len(category))):
                    assert all((i - s) % N >= k for i in range(1, k))
                    assert ((-v) * pow(u, -1, N)) % N >= k
                    reference = roots(rows, s, u, v, k)
                    # The scalar audit starts at raw 0 of the selected frame.
                    # Independent-reset feasibility to the first mark is equivalent,
                    # since any state there has some predecessor at every earlier step.
                    assert reference == (local, joined), ((s, u, v, k), reference, (local, joined))
                    checked += 1
            summary[tag] = dict(sha256=sha(raw_result), count=len(available),
                                status_counts=[[a, b, n] for (a, b), n in sorted(statuses.items())],
                                scalar_audits=checked)
            print(tag, summary[tag]["status_counts"], flush=True)
    evidence = dict(status="PASS", corpus_sha256=sha(raw), plants_sha256=sha(plants), plants=6,
                    prior_exposure=True, coordinates="zero-based, header-inclusive, half-open",
                    source_sha256={name: sha((HERE / name).read_bytes())
                                   for name in ("audit.py", "run.py", "scan.cpp")},
                    results=summary)
    (HERE / "audit.json").write_text(json.dumps(evidence, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
