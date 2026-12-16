import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "quinary_trace_rank"))
from run import SOURCE, digest
from selected import policies


def main():
    source = HERE / "result.json"
    known = json.loads(source.read_bytes())
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    fit = next(r for r in known["results"] if r["policies"] == ["long_1"]
               and not r["progression"] and r["count"] == 5)
    q = {int(x): v for x, v in fit["key"].items()}
    shifts = [{(i+d) % 83 for d in fit["offsets"]} for i in range(83)]
    assert all({q[x] for x in s} <= shifts[i] for s, i in zip(fit["sets"], fit["shifts"], strict=True))
    out = {}
    for name, tied in policies().items():
        if not name.startswith("caboose_"):
            continue
        counts = {"fits": 0, "contradiction": 0, "unknown": 0}
        first = None
        for group in tied:
            eyes = sorted({rows[p][i] for p, i in group})
            present = {q[x] for x in eyes if x in q}
            starts = [i for i, s in enumerate(shifts) if present <= s]
            if not starts:
                counts["contradiction"] += 1
                if first is None:
                    first = dict(group=group, eyes=eyes, known_positions=sorted(present))
            elif all(x in q for x in eyes):
                counts["fits"] += 1
            else:
                counts["unknown"] += 1
        out[name] = dict(counts=counts, first_contradiction=first)
        print(name, counts)
    report = dict(hashes={p.name: digest(p) for p in (SOURCE, source, Path(__file__), HERE / "REPLAY_PLAN.md")},
                  coordinates="zero-based header-inclusive", known_eyes=len(q), results=out)
    (HERE / "replay.json").write_text(json.dumps(report, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()
