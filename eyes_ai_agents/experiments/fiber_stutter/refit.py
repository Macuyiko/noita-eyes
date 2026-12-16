import json
from concurrent.futures import ThreadPoolExecutor

from exact import solve
from forecast import COPIES, GAPS, HERE, REPEATS, SOURCE, passage_maps, sha


def main():
    fit_path = HERE / "result.json"
    fit = json.loads(fit_path.read_bytes())
    assert fit["corpus_sha256"] == sha(SOURCE)
    rows = json.loads(SOURCE.read_bytes())["full"]
    assert sum(map(len, rows.values())) == 1036
    training = [tuple(sorted((int(k), v) for k, v in m.items())) for m in fit["maps"]]
    jobs = {}
    for name, offsets in (("full", range(24)), ("repeat", REPEATS)):
        for gaps in GAPS:
            maps = passage_maps(rows, gaps, offsets)
            assert all(edge in training[0] for edge in maps[0])
            key = tuple(tuple(m) for m in maps[1:])
            jobs.setdefault(key, []).append((name, gaps))
    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(lambda extra: solve(list(map(dict, training + list(extra))), 3), jobs))
    receipt = dict(hashes={p.name: sha(p) for p in (SOURCE, fit_path, HERE / "exact.py",
                                                    HERE / "forecast.py", HERE / "FORECAST_PLAN.md",
                                                    HERE / "exact.json", HERE / "forecast.json",
                                                    HERE / "refit.py")},
                   copies=COPIES, results=[dict(cases=cases, **r)
                                           for cases, r in zip(jobs.values(), results)])
    (HERE / "refit.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print([(r["cases"], r["status"]) for r in receipt["results"]])


if __name__ == "__main__":
    main()
