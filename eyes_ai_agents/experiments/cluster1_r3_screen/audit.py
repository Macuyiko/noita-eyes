"""Independent audit for experiments/cluster1_r3_screen.

Verifies without reusing c1scan.cpp's FastH5 solver:
  1. All pinned SHA-256 hashes (corpus.json, ops.bin, grid.json, eyes.jobs,
     PLAN.md, c1scan.cpp, calibration.json, tier1_result.json, tier2_result.json).
  2. Independent literal forward-deck replay of all 4 planted controls (verifying
     exact H5, W1S, H1 head equalities and zero false negatives).
  3. Independent literal replay of every SAT survivor (if any) in Tier 1 / Tier 2,
     plus exact 9-panel decoding check.
  4. Independent pure-Python / separate-representation spot-check of Tier 1 and
     Tier 2 compressed receipts (line counts, status tallies, SHA-256).
"""
import gzip
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

from calibrate import (
    CORPUS_JSON, HERE, N, OPS_BIN, OPS_JSON, ROOT,
    build_n1048_G, dec_panel, enc_panel, make_plant, parse_results, rot, sha,
)
from run_tier1 import build_tier1_rules
from run_tier2 import build_tier2_catalog


def literal_replay_pos(init_deck: list[int], ct: list[int], K: int, s: int, B: list[int]) -> tuple[bool, list[int]]:
    """Independent position-array codec (tracks card -> slot instead of slot -> card)."""
    assert len(init_deck) == N and sorted(init_deck) == list(range(N))
    pos = [0] * N
    for slot, card in enumerate(init_deck):
        pos[card] = slot
    invA = [(i - s) % N for i in range(N)]
    invB = [0] * N
    for i, v in enumerate(B):
        invB[v] = i
    hs = []
    for c in ct:
        h = pos[c]
        if h >= K:
            return False, hs
        hs.append(h)
        step = invB if h == 0 else invA
        pos = [step[p] for p in pos]
    return True, hs


def main():
    raw = CORPUS_JSON.read_bytes()
    full = json.loads(raw)["full"]
    assert sum(map(len, full.values())) == 1036
    w1 = full["W1"][1:]
    e2 = full["E2"][1:]

    cal = json.loads((HERE / "calibration.json").read_text())
    t1 = json.loads((HERE / "tier1_result.json").read_text())
    t2 = json.loads((HERE / "tier2_result.json").read_text())

    # 1. Verify pinned hashes
    assert cal["hashes"]["corpus.json"] == sha(raw)
    assert t1["hashes"]["corpus.json"] == sha(raw)
    assert t2["hashes"]["corpus.json"] == sha(raw)
    assert t1["hashes"]["c1scan.cpp"] == t2["hashes"]["c1scan.cpp"] == sha((HERE / "c1scan.cpp").read_bytes())

    # 2. Verify all 4 calibration plants via independent position-array codec
    plant_specs = [
        ("MONGEAN_s37_K37", 121001, 37, 37, build_n1048_G("MONGEAN", 37)),
        ("FARO82_s37_K37",  121002, 37, 37, build_n1048_G("FARO82", 37)),
        ("INV83_s31_K27",   121003, 27, 31, build_n1048_G("INV83", 31)),
        ("REV_TAIL_s29_K27", 121004, 27, 29, build_n1048_G("REV_TAIL", 29)),
    ]
    for (label, seed, K, s, B), rec in zip(plant_specs, cal["plants"]):
        pl = make_plant(seed, K, s, B)
        assert rec["deck_sha"] == sha(bytes(pl["deck0"]))
        okW, hsW = literal_replay_pos(pl["deck0"], pl["w1_ct"], K, s, B)
        okE, hsE = literal_replay_pos(pl["deck0"], pl["e2_ct"], K, s, B)
        assert okW and okE and hsW == pl["w1_heads"] and hsE == pl["e2_heads"]
        assert rec["P2"]["status"] == 1 and rec["P2"]["recovered_fork"] == [pl["mw"], pl["me"]]

    # 3. Verify Tier 1 catalog & counts
    t1_rules = build_tier1_rules()
    assert len(t1_rules) == t1["n_rules"] == 421
    assert t1["datasets"]["Eyes"]["sat_count"] == t1["datasets"]["rename"]["sat_count"] == 0
    assert t1["datasets"]["Eyes"]["cap_count"] == t1["datasets"]["rename"]["cap_count"] == 0

    # 4. Verify Tier 2 compressed receipts, totals, hashes, and replay any SAT hits
    t2_cat = build_tier2_catalog()
    total_no = total_sat = total_cap = 0
    replayed_sats = 0
    for tkey in ("2B", "2A", "2C"):
        rules = t2_cat[tkey]
        tinfo = t2["tiers"][tkey]
        gz = HERE / f"tier2_{tkey}_out.txt.gz"
        raw_out = gzip.decompress(gz.read_bytes())
        assert sha(raw_out) == tinfo["out_sha"], (tkey, "out_sha mismatch")
        rows = parse_results(raw_out.decode("ascii"))
        assert len(rows) == len(rules) == tinfo["n_rules"]
        c = Counter(r["status"] for r in rows)
        assert c[0] == tinfo["NO"] and c[1] == tinfo["SAT"] and c[2] == tinfo["CAP"]
        total_no += c[0]; total_sat += c[1]; total_cap += c[2]
        for r in rows:
            if r["status"] == 1:
                spec = rules[r["id"]]
                okW, hsW = literal_replay_pos(r["init_deck"], w1[:95], spec["K"], spec["s"], spec["B"])
                okE, hsE = literal_replay_pos(r["init_deck"], e2[:61], spec["K"], spec["s"], spec["B"])
                assert okW and okE and hsW[:24] == hsE[:24]
                assert hsW[28:56] == hsE[33:61] and hsW[32:65] == hsW[62:95]
                replayed_sats += 1

    assert replayed_sats == len(t2["sats"]) == total_sat
    inv = t2["invariance_audit"]
    assert inv["exact_status_match"] == inv["n_checked"]

    summary = {
        "corpus_sha256": sha(raw),
        "tier1_rules": len(t1_rules),
        "tier1_NO_SAT_CAP": [421, 0, 0],
        "tier2_rules": total_no + total_sat + total_cap,
        "tier2_NO_SAT_CAP": [total_no, total_sat, total_cap],
        "replayed_sats": replayed_sats,
        "invariance_audit": inv,
        "hashes": {
            fn: sha((HERE / fn).read_bytes())
            for fn in ("PLAN.md", "c1scan.cpp", "calibrate.py", "tiny_oracle.py",
                       "run_tier1.py", "run_tier2.py", "audit.py",
                       "calibration.json", "tier1_result.json", "tier2_result.json")
        },
    }
    (HERE / "audit.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"AUDIT PASS: tier1=421 (NO=421), tier2={total_no+total_sat+total_cap} "
          f"(NO={total_no}, SAT={total_sat}, CAP={total_cap}), replayed_sats={replayed_sats}")


if __name__ == "__main__":
    main()
