import itertools
import json
from collections import Counter
from pathlib import Path

from decoder import inputs
from run import COPIES, HERE, REPEATS, SOURCE, digest, partition
from wheel_fit import plant
from wheel_pairing import closure
from wheel_pairing_audit import check


def caboose():
    # The same raw positions result with gaps 11 or 12 on repeat offsets.
    variants = []
    for gaps in itertools.product((11, 12), repeat=2):
        variants.append({k: tuple((p, start+k+2*(j >= 2 and k >= gaps[j-2]))
                                  for j, (p, start) in enumerate(COPIES))
                         for k in REPEATS})
    assert all(v == variants[0] for v in variants)
    return variants[0]


def explore(rows, regular, copies):
    offsets = tuple(copies)
    cores = []
    checks = {}
    skipped = 0
    for k in range(len(offsets)+1):
        for subset in itertools.combinations(offsets, k):
            mask = frozenset(subset)
            if any(core <= mask for core in cores):
                skipped += 1
                continue
            ties = partition([*regular, *(copies[i] for i in subset)])
            r = closure(rows, ties)
            checks[subset] = "collision" in r
            if "collision" in r:
                cores.append(mask)
                r["offsets"] = subset
                r["flip"] = 30
                r["audit"] = check(rows, ties, r)
    minimal = []
    for mask in cores:
        subset = tuple(sorted(mask))
        ties = partition([*regular, *(copies[i] for i in subset)])
        r = closure(rows, ties)
        r["flip"] = 30
        minimal.append(dict(offsets=subset, collision=r["collision"],
                            audit=check(rows, ties, r), certificate=r))
        assert all(not checks[tuple(x for x in subset if x != i)] for i in subset)
    single = []
    for offset, group in copies.items():
        for pos in group:
            ties = partition([*regular, *(v if i != offset else tuple(x for x in v if x != pos)
                                          for i, v in copies.items())])
            r = closure(rows, ties)
            if "collision" in r:
                r["flip"] = 30
                check(rows, ties, r)
            single.append(dict(offset=offset, isolated=pos, collision=r.get("collision")))
    assert len(checks)+skipped == 2**len(offsets)
    return dict(tested=len(checks), skipped=skipped, minimal=minimal,
                unresolved=sorted(k for k, value in checks.items() if not value),
                single=single)


def main():
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    baseline = inputs()
    copied = caboose()
    tied = baseline["0_repeat_(11, 11)"]
    synthetic, known = plant(rows, tied)
    assert closure(synthetic, tied, known["key"]).get("collision") is None
    result = {}
    for trim in (0, 1):
        reg = baseline[f"windows_{trim}"]
        assert partition([*reg, *copied.values()]) == baseline[f"{trim}_repeat_(11, 11)"]
        report = explore(rows, reg, copied)
        result[trim] = report
        print(trim, report["tested"], report["skipped"],
              Counter(len(x["offsets"]) for x in report["minimal"]),
              [x["offsets"] for x in report["minimal"]],
              [(x["offset"], x["isolated"]) for x in report["single"] if x["collision"] is None])
    receipt = dict(hashes={p.name: digest(p) for p in
                          (SOURCE, Path(__file__), HERE / "decoder.py", HERE / "PAIR_CORE_PLAN.md",
                           HERE / "wheel_pairing.py", HERE / "wheel_pairing_audit.py")},
                  coordinates="zero-based header-inclusive destination; normalized offsets separately",
                  copies=copied, results=result, known_plant=True)
    (HERE / "pair_core.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
