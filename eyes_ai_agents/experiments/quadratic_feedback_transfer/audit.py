"""Verify the frozen scores by streaming decoded prefixes in panel order."""

import json
import random
from collections import Counter
from pathlib import Path

from run import HERE, ROOT, base


def replay(rows, key):
    by_code = [Counter() for _ in range(3)]
    by_quad = [Counter() for _ in range(3)]
    scores = [0, 0, 0]
    seen = set()
    edges = [0, 0, 0]
    chart, r, a, b = key
    lookup = list(range(83))
    if chart:
        lookup = [0]*83
        for i in range(1, 83):
            lookup[(pow(i, -1, 83)+chart-1) % 83] = i
    decoded = []
    for panel, line in enumerate(rows):
        stage = (panel >= 5) + (panel >= 7)
        local = [lookup[x] for x in line]
        codes = [(local[t] - r*local[t-2] - (a*local[t-1]+b)*local[t-1]) % 83
                 for t in range(2, len(local))]
        decoded.append(codes)
        prefix = tuple()
        for t, x in enumerate(line):
            prefix += (x,)
            if t < 3 or prefix in seen:
                continue
            seen.add(prefix)
            edges[stage] += 1
            bigram = tuple(codes[t-3:t-1])
            quad = prefix[-4:]
            for earlier in (range(stage) if stage else [0]):
                scores[stage] += by_code[earlier][bigram] - by_quad[earlier][quad]
            by_quad[stage][quad] += 1
            by_code[stage][bigram] += 1
    return scores, edges, decoded


def check_case(rows, fitted):
    entries = fitted["shortlist"]
    assert len(entries) == len({tuple(item["key"]) for item in entries}) == 32
    assert entries == sorted(entries, key=lambda e: (-e["validation"], -e["discovery"], e["key"]))
    for i, entry in enumerate(entries):
        scores, edges, decoded = replay(rows, entry["key"])
        assert scores[:2] == [entry["discovery"], entry["validation"]]
        assert edges == fitted["stage_edges"]
        if i == 0:
            assert scores[2] == fitted["reserve_score"]
            winner = decoded
    assert fitted["unique"] == (entries[0]["validation"] > entries[1]["validation"])
    return winner


def main():
    source = HERE/"result.json"
    report = json.loads(source.read_bytes())
    raw = (ROOT/"data/corpus.json").read_bytes()
    assert base.sha(raw) == report["hashes"]["corpus"]
    assert report["stage_panels"] == [list(range(5)), [5, 6], [7, 8]]
    files = dict(prose=base.PROSE, runner=HERE/"run.py", base=Path(base.__file__),
                 scorer=base.HERE/"score.cpp", binary=base.HERE/"score")
    assert all(base.sha(path.read_bytes()) == report["hashes"][name] for name, path in files.items())
    for plant in report["plants"]:
        dec = check_case(plant["rows"], plant["fitted"])
        assert plant["correct"] and plant["fitted"]["unique"] and dec == plant["codes"]
        assert base.sha(bytes(plant["key"])) == report["key_sha256"][str(plant["seed"])]
        assert plant["key"] == plant["fitted"]["shortlist"][0]["key"]
    assert report["gate"] and len(report["plants"]) == 4
    actual = list(json.loads(raw)["full"].values())
    assert sum(map(len, actual)) == 1036
    summaries = {}
    for offset, frame in enumerate(base.MODES):
        screened = report["target"][frame]
        for name, fitted in screened.items():
            labels = list(range(83)) if name == "eyes" else random.Random(int(name)).sample(range(83), 83)
            rows = [[labels[x] for x in row[offset:]] for row in actual]
            check_case(rows, fitted)
        eyes = screened["eyes"]
        controls = [screened[str(seed)]["reserve_score"] for seed in report["controls"]]
        summaries[frame] = dict(target=eyes["reserve_score"], controls=controls,
                                unique=eyes["unique"], lead=eyes["unique"] and eyes["reserve_score"] > max(controls),
                                key_sha256=base.sha(bytes(eyes["shortlist"][0]["key"])))
    receipt = dict(status="PASS", checked_scores=32*12, result_sha256=base.sha(source.read_bytes()),
                   audit_sha256=base.sha(Path(__file__).read_bytes()), summaries=summaries)
    (HERE/"audit.json").write_text(json.dumps(receipt, indent=2)+"\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
