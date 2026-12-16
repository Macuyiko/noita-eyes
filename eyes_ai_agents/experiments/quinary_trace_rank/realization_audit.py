import json
from collections import defaultdict

from realization import digits, groups, prior, verify
from run import HERE, SOURCE, digest, reduce
from selected import partition, policies


def audit(rows, chart, tied, witness):
    h = witness["hidden"]
    states = {(p, i): (*(chart[k] for k in digits(x)), h[p][i])
              for p, row in rows.items() for i, x in enumerate(row)}
    assert verify(rows, tied, states, witness["reset"]) == witness["occupied"]
    repeat = defaultdict(list)
    for p, i in groups(rows):
        repeat[states[p, i-1], rows[p][i]].append((p, i))
    merged = partition([*tied, *repeat.values()])
    fail = []
    for group in merged:
        n = len(group)
        a = list(map(list, zip(*(states[prior(x)] for x in group))))
        b = list(map(list, zip(*(states[x] for x in group))))
        ranks = [len(reduce([[1]*n]+m, n)[0]) for m in (a, b, a+b)]
        if len(set(ranks)) > 1:
            fail.append(dict(positions=group, ranks=ranks))
    return dict(policy=witness["policy"], reset=witness["reset"], chart=chart,
                classes=len(merged), failed_count=len(fail), first_failure=next(iter(fail), None))


def main():
    source = HERE / "realization.json"
    raw = json.loads(source.read_bytes())
    assert raw["hashes"]["corpus.json"] == digest(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    cases = policies()
    verified = [audit(rows, w["chart"], cases[w["policy"]], w)
                for w in raw["charts"] if "hidden" in w]
    result = dict(source_sha256=digest(source),
                  code_sha256=digest(HERE / "realization_audit.py"), verified=verified)
    (HERE / "realization_audit.json").write_text(json.dumps(result, indent=2)+"\n",
                                                 encoding="utf-8")
    print("witnesses", len(verified), "compatible", sum(not w["failed_count"] for w in verified),
          "failed range", sorted(set(w["failed_count"] for w in verified)))


if __name__ == "__main__":
    main()
