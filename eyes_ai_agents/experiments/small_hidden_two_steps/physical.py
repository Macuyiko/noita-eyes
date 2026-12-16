import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83


def main():
    corpus = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(corpus)["full"]
    raw = (HERE / "result.json").read_bytes()
    result = json.loads(raw)
    lag_raw = (HERE / "lag.json").read_bytes()
    lag = json.loads(lag_raw)
    assert hashlib.sha256(corpus).hexdigest() == lag["corpus_sha256"] == result["corpus_sha256"]
    fit = runpy.run_path(str(HERE / "run.py"))["fit"]
    copies = [full[p][i:j] for p, i, j in result["spans"]]
    geometric = [tuple(g) for g, test in result["normalized"] if test["witness"]]
    eligible = [entry[:2] for entry in lag["frames"]["external"]["candidates"]
                if entry[2] <= 23 <= entry[3]]
    narrowest = min(eligible, key=lambda pair: (pair[1] - pair[0], abs(sum(pair) - Q), pair))
    order = [[41, 60], narrowest, [38, 52], [30, 53]]
    pairs = [pair for pair in order if pair in eligible]
    probes = []
    key = None
    for pair in pairs:
        for groups in geometric:
            result_fit = fit(copies, groups, 4, pair)
            probes.append([pair, groups, result_fit])
            print(pair, groups, result_fit["status"], flush=True)
            if result_fit["witness"]:
                key = {"pair": pair, "groups": groups, **result_fit["witness"]}
                break
        if key:
            break
    receipt = {"corpus_sha256": hashlib.sha256(corpus).hexdigest(),
               "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "lag_sha256": hashlib.sha256(lag_raw).hexdigest(),
               "precursor_sha256": hashlib.sha256(raw).hexdigest(),
               "coordinates": "zero-based, header-inclusive, half-open",
               "pairs": pairs, "probes": probes, "key": key, "prior_exposure": True}
    (HERE / "physical.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
