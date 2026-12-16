"""Independent audit + ledger registration for experiments/cluster1_trimmed_cores."""
import csv
import gzip
import hashlib
import io
import json
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/cluster1_r3_screen"))
from calibrate import CORPUS_JSON, N, build_n1048_G, parse_results, sha
from run_trimmed import make_overhang_breaking_plant


def pos_replay(deck, ct, K, s, B):
    pos = [0] * N
    for sl, c in enumerate(deck): pos[c] = sl
    invA = [(i - s) % N for i in range(N)]
    invB = [0] * N
    for i, v in enumerate(B): invB[v] = i
    hs = []
    for c in ct:
        h = pos[c]
        if h >= K: return False, hs
        hs.append(h)
        st = invB if h == 0 else invA
        pos = [st[p] for p in pos]
    return True, hs


def main():
    raw = CORPUS_JSON.read_bytes()
    res = json.loads((HERE / "result.json").read_text())
    assert res["hashes"]["corpus.json"] == sha(raw)
    assert res["hashes"]["c1trim.cpp"] == sha((HERE / "c1trim.cpp").read_bytes())

    plant_specs = [
        ("MONGEAN_s37_K37",  123001, 37, 37, build_n1048_G("MONGEAN", 37)),
        ("FARO82_s37_K37",   123002, 37, 37, build_n1048_G("FARO82", 37)),
        ("INV83_s31_K27",    123003, 27, 31, build_n1048_G("INV83", 31)),
        ("REV_TAIL_s29_K27", 123004, 27, 29, build_n1048_G("REV_TAIL", 29)),
    ]
    for (lbl, seed, K, s, B), rec in zip(plant_specs, res["calibration"]["plants"]):
        pl = make_overhang_breaking_plant(seed, K, s, B)
        okW, hsW = pos_replay(pl["deck0"], pl["w1_ct"], K, s, B)
        okE, hsE = pos_replay(pl["deck0"], pl["e2_ct"], K, s, B)
        assert okW and okE and hsW == pl["w1_h"] and hsE == pl["e2_h"]
        assert rec["exact_fork"]

    for dname in ("Eyes", "rename"):
        d = res["tier1"][dname]
        raw_out = gzip.decompress((HERE / f"tier1_{dname}_out.txt.gz").read_bytes())
        assert sha(raw_out) == d["out_sha"]
        rows = parse_results(raw_out.decode("ascii"))
        assert len(rows) == 536 and all(r["status"] == 0 for r in rows)

    audit = dict(
        corpus_sha256=sha(raw), n_rules=536, NO_SAT_CAP=[536, 0, 0],
        hashes={fn: sha((HERE / fn).read_bytes())
                for fn in ("PLAN.md", "c1trim.cpp", "run_trimmed.py", "result.json", "RESULTS.md")},
    )
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print("TRIMMED AUDIT PASS")

    if "--register" in sys.argv:
        L, M = ROOT / "ledger.csv", ROOT / "SHA256SUMS.txt"
        before, manifest = L.read_bytes(), M.read_bytes()
        rows = list(csv.DictReader(io.StringIO(before.decode("utf-8"), newline="")))
        ev = "experiments/cluster1_trimmed_cores/RESULTS.md"
        if any(r["evidence"] == ev for r in rows):
            print("already registered"); return
        nid = "N" + str(1 + max(int(r["id"][1:]) for r in rows if r["id"].startswith("N") and r["id"][1:].isdigit()))
        asha = sha((HERE / "audit.json").read_bytes())
        rsha = sha((HERE / "result.json").read_bytes())
        scope = (
            "Full1036 loaded, exposed. Trimmed repeat-supported Cluster-1 cores ONLY (zero overhang, zero overlap): "
            "H5_trim W1[30:52)~E2[35:57) (L22 R7) + W1S_trim W1[34:60)~W1[64:90) (L26 R6), all private gaps free "
            "(5/10/12 bits), arbitrary P0 in S_83, common raw1 reset. All 536 flagship rules (184 N1067 max + 237 "
            "extra N1048 all-82-stride K27 + 115 N1048 space-last j=K-1) -> 536/536 NO, 0 SAT, 0 CAP (94.5s; "
            "identical rename 536/536 NO). Calibration: 4/4 overhang-breaking arbitrary-deck plants exact fork "
            "recovery; 0/80 wrong-rule false positives. Native exhaustive search, not DRAT. "
            f"ResultSHA256={rsha} AuditSHA256={asha}"
        )
        revisit = (
            "Confirms N1208/N1209 exclusions are not greedy overhang artefacts. Pivot out of K<=41 zero-homophony "
            "R3 into homophonic K=83 right-update (R1), wide-alphabet K>41 repeat-skip, or non-R3 state mechanisms."
        )
        buf = io.StringIO(newline="")
        csv.writer(buf, lineterminator="\r\n" if b"\r\n" in before else "\n").writerow(
            [nid, "Trimmed zero-overhang repeat-core Cluster-1 screen of 536 flagship R3 rules", "OBSERVED", scope, ev, revisit]
        )
        after = before + buf.getvalue().encode("utf-8")
        old_l, new_l = f"{sha(before)}  ledger.csv".encode(), f"{sha(after)}  ledger.csv".encode()
        assert manifest.count(old_l) == 1 and L.read_bytes() == before and M.read_bytes() == manifest
        (HERE / "ledger_before.bin").write_bytes(before)
        (HERE / "manifest_before.bin").write_bytes(manifest)
        L.write_bytes(after)
        M.write_bytes(manifest.replace(old_l, new_l))
        print("REGISTERED", nid)


if __name__ == "__main__":
    main()
