import hashlib
import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCRIPT = HERE / "run.py"
BUILD = runpy.run_path(str(SCRIPT))
BASE = BUILD["BASE"]


def sha(payload):
    return hashlib.sha256(payload).hexdigest()


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(raw)["full"]
    prior = (ROOT / "experiments/keyed_digit_quotient/reduction.json").read_bytes()
    reduced = json.loads(prior)
    assert reduced["corpus_sha256"] == sha(raw)
    records = []
    for r in reduced["results"]:
        if r["axis"] != 0:
            continue
        maps = BASE["actions"](full, r["trim"])
        candidates = BUILD["list_blocks"](BUILD["initial_graph"](maps, r["excluded"]), (3, 4))
        left, _, counts = BUILD["strip_candidates"](candidates, BUILD["signatures"](candidates, maps))
        counts_by_size = {size: sum(len(b) == size for b in left) for size in (3, 4)}
        records.append({"trim": r["trim"], "pruning_counts": counts, "remaining_by_size": counts_by_size,
                        "minimum_options_per_symbol": min(sum(c in b for b in left) for c in range(83))})
        print(r["trim"], counts, counts_by_size, flush=True)
    receipt = {"corpus_sha256": sha(raw), "prior_sha256": sha(prior), "builder_sha256": sha(SCRIPT.read_bytes()),
               "source_sha256": sha(Path(__file__).read_bytes()), "records": records,
               "coordinates": "zero-based, header-inclusive, half-open", "prior_exposure": True}
    (HERE / "catalogue.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
