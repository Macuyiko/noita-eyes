import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    audit_raw = (HERE / "audit.json").read_bytes()
    results_raw = (HERE / "result.json").read_bytes()
    frequency_raw = (HERE / "histogram.json").read_bytes()
    audit, results, frequency = map(json.loads, (audit_raw, results_raw, frequency_raw))
    expected = sha((ROOT / "data/corpus.json").read_bytes())
    assert audit["corpus_sha256"] == results["corpus_sha256"] == frequency["corpus_sha256"] == expected
    assert audit["result_sha256"] == frequency["base_sha256"] == sha(results_raw)
    assert audit["source_sha256"] == frequency["helper_sha256"] == sha((HERE / "audit.py").read_bytes())
    assert frequency["source_sha256"] == sha((HERE / "histogram.py").read_bytes())
    assert frequency["geometry_sha256"] == sha((ROOT / "data/raw/messages.txt").read_bytes())
    assert audit["status"] == "PASS"
    assert sum(line["forced"] for line in audit["unique"].values()) == 1036
    assert [r["panel"] for r in results["cases"] if r.get("new_triangles") == 4] == ["W2","E3","W3"]
    assert [r["panels"] for r in frequency["cases"]] == [["W2"], ["E3"], ["W3"], ["W2","E3","W3"]]
    for case in frequency["cases"]:
        assert case["status"] is False and case["canonical_positive"] and case["verified"]
        assert all(sha((HERE / name).read_bytes()) == h for name,h in case["proof_hashes"].items())
        manifest = next(x for x in case["proof_hashes"] if x.endswith(".proof.log"))
        assert b"s VERIFIED" in (HERE / manifest).read_bytes()
    receipt = dict(status="PASS", geometry_audit=sha(audit_raw), frequency_proofs=sha(frequency_raw),
                   source_sha256=sha(Path(__file__).read_bytes()), fixed_tiles=1036,
                   minimum_trade_sizes=dict(W2=4,E3=4,W3=4), checked_histogram_exclusions=4)
    (HERE / "receipt.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
