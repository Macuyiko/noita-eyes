import hashlib
import json
import runpy
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT / "experiments/pair91_ranked_holes/fixed_deck.json"
HELPER = PRIOR.with_name("recheck.py")
EXCLUDE = runpy.run_path(str(HELPER))["exclude"]
ORDERS = {
    "lex": [(a, b) for a in range(14) for b in range(a + 1, 14)],
    "colex": [(a, b) for b in range(14) for a in range(b)],
}


def audit_branch(job):
    framing, mode, row, panels = job
    assert row["result"]["Status"] == "excluded"
    status, nodes = EXCLUDE(panels, row["deck"], ORDERS[mode], 1000000)
    assert status is True and nodes == row["result"]["Nodes"]
    return [framing, mode, row["branch"], nodes]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    prior = PRIOR.read_bytes()
    raw = json.loads(data)
    panels = [raw["full"][name] for name in raw["names"]]
    jobs = []
    bindings = {}
    controls = {}
    for framing, filename in (("external", "fast_fixed.json"), ("ordinary", "fast_fixed_ordinary.json")):
        payload = (HERE / filename).read_bytes()
        bindings[filename] = sha(payload)
        result = json.loads(payload)
        assert result["corpus_sha256"] == sha(data) and result["prior_sha256"] == sha(prior)
        assert result["code_sha256"] == sha((HERE / "RankedSearch.cs").read_bytes())
        assert result["driver_sha256"] == sha((HERE / "fast_fixed.ps1").read_bytes())
        assert result["framing"] == framing
        sequence = [row[1:] if framing == "external" else row for row in panels]
        assert sum(map(len, sequence)) == (1027 if framing == "external" else 1036)
        before = json.loads(prior)
        for mode, cases in result["results"].items():
            assert len(cases) == 28
            for branch, row in enumerate(cases):
                assert row["branch"] == branch and row["deck"] == before["target"][mode][branch]["deck"]
                jobs.append((framing, mode, row, sequence))
            control = result["controls"][mode]
            source = before["controls"][mode]
            assert control["Status"] == "fit"
            assert control["Chart"] == source["true_chart"]
            # Decode in the original position frame and re-encode using
            # the same known initial order across all nine panels.
            inverse_chart = {r: c for c, r in enumerate(control["Chart"])}
            count = 0
            for panel in source["panels"]:
                deck = list(range(14))
                for symbol in panel:
                    a, b = ORDERS[mode][control["Chart"][symbol]]
                    i, j = sorted((deck.index(a), deck.index(b)))
                    assert 0 < i < j
                    assert inverse_chart[ORDERS[mode].index(tuple(sorted((deck[i], deck[j]))) )] == symbol
                    deck[0], deck[i], deck[j] = deck[i], deck[j], deck[0]
                    count += 1
            assert count == 1027
            controls[mode] = {"cells_replayed": count, "exact_chart": True}
    assert len(jobs) == 112
    with ProcessPoolExecutor(max_workers=8) as pool:
        checks = list(pool.map(audit_branch, jobs, chunksize=2))
    assert len(checks) == 112
    receipt = {
        "corpus_sha256": sha(data), "prior_sha256": sha(prior), "helper_sha256": sha(HELPER.read_bytes()),
        "audit_code_sha256": sha(Path(__file__).read_bytes()), "receipts_sha256": bindings,
        "coordinates": "zero-based, header-inclusive, half-open", "checks": checks, "controls": controls,
    }
    (HERE / "audit.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("PASS: all 112 deck/framing exclusions and two exact planted charts.")


if __name__ == "__main__":
    main()
