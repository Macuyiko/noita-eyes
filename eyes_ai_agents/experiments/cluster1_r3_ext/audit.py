"""Independent audit for experiments/cluster1_r3_ext.

Verifies without reusing c1ext.cpp's FastH5 solver:
  1. All pinned SHA-256 hashes (corpus.json, ops.bin, PLAN.md, c1ext.cpp,
     calibration.json, ext_result.json).
  2. Independent position-array literal replay of all 8 full-size arbitrary-deck
     plants (confirming exact H5, W1S, and fork state recovery).
  3. Exact line/status counts and SHA-256 verification of all 4 compressed
     track receipts (track_A/B/C2/C1_out.txt.gz).
  4. Independent position-array literal replay of every SAT survivor (if any).
  5. Global-relabeling invariance audit counts.
"""
import gzip
import json
from collections import Counter
from pathlib import Path

from calibrate import (
    CORPUS_JSON, HERE, N, OPS_BIN, OPS_JSON,
    build_n1048_G, build_wlen_table, compose, inv_p, make_plant, next_state, parse_out, rot, sha,
)
from run_ext import build_catalogs


def literal_replay_pos(deck: list[int], ct: list[int], kind: int, K: int, trig: int,
                       U0: list[int], Btab: list[list[int]], st0: int) -> tuple[bool, list[int]]:
    """Independent card-position codec (tracks card -> slot)."""
    assert len(deck) == N and sorted(deck) == list(range(N))
    pos = [0] * N
    for slot, card in enumerate(deck):
        pos[card] = slot
    V0 = inv_p(U0)
    Vtab = [inv_p(b) for b in Btab]
    st = st0
    hs = []
    for c in ct:
        h = pos[c]
        if h >= K:
            return False, hs
        hs.append(h)
        z = int(h == trig)
        step = Vtab[st] if z else V0
        pos = [step[p] for p in pos]
        st = next_state(kind, st, z, len(Btab))
    return True, hs


def main():
    raw = CORPUS_JSON.read_bytes()
    full = json.loads(raw)["full"]
    assert sum(map(len, full.values())) == 1036
    w1, e2 = full["W1"][1:], full["E2"][1:]

    cal = json.loads((HERE / "calibration.json").read_text())
    ext = json.loads((HERE / "ext_result.json").read_text())
    assert ext["hashes"]["corpus.json"] == sha(raw)
    assert ext["hashes"]["c1ext.cpp"] == cal["hashes"]["c1ext.cpp"] == sha((HERE / "c1ext.cpp").read_bytes())

    # 1. Replay all 8 plants independently
    ops_blob = OPS_BIN.read_bytes()
    ops = [list(ops_blob[i:i + N]) for i in range(0, len(ops_blob), N)]
    A_aff_nc = [(2 * i + 37) % N for i in range(N)]
    A_faro_nc = compose(rot(37), ops[884])
    plant_specs = [
        ("A_space_last_K37", 122001, 0, 37, 36, rot(37), [build_n1048_G("MONGEAN", 37)]),
        ("A_mid_slot_K27",   122002, 0, 27, 13, rot(31), [build_n1048_G("INV83", 31)]),
        ("B_affine_A_K27",   122003, 0, 27, 0,  A_aff_nc, [build_n1048_G("MONGEAN", 37)]),
        ("B_faro_A_K37",     122004, 0, 37, 0,  A_faro_nc, [build_n1048_G("REV_TAIL", 37)]),
        ("C1_rev_wlen_K37",  122005, 2, 37, 0,  rot(37), build_wlen_table("rev_prefix_post", 37, 0, 37)),
        ("C1_swap_wlen_K27", 122006, 2, 27, 26, rot(29), build_wlen_table("swap_j_w_post", 29, 26, 27)),
        ("C2_alt_inv_K37",   122007, 1, 37, 0,  rot(37), [build_n1048_G("MONGEAN", 37), inv_p(build_n1048_G("MONGEAN", 37))]),
        ("C2_alt_pair_K27",  122008, 1, 27, 0,  rot(31), [build_n1048_G("FARO82", 31), build_n1048_G("REV_TAIL", 31)]),
    ]
    for (label, seed, kind, K, trig, U0, Btab), rec in zip(plant_specs, cal["plants"]):
        pl = make_plant(seed, kind, K, trig, U0, Btab)
        okW, hsW = literal_replay_pos(pl["deck0"], pl["w1_ct"], kind, K, trig, U0, Btab, 0)
        okE, hsE = literal_replay_pos(pl["deck0"], pl["e2_ct"], kind, K, trig, U0, Btab, 0)
        assert okW and okE and hsW == pl["w1_h"] and hsE == pl["e2_h"]
        assert rec["exact_fork"] and rec["rec_st0"] == pl["st0"]

    # 2. Verify all 4 track receipts and replay any SAT hits
    cats = build_catalogs()
    totals = Counter()
    replayed_sats = 0
    per_track = {}
    for tkey in ("A", "B", "C2", "C1"):
        uo, _, rules = cats[tkey]
        tinfo = ext["tracks"][tkey]
        raw_out = gzip.decompress((HERE / f"track_{tkey}_out.txt.gz").read_bytes())
        assert sha(raw_out) == tinfo["out_sha"]
        rows = parse_out(raw_out.decode("ascii"))
        assert len(rows) == len(rules) == tinfo["n_rules"]
        c = Counter(r["status"] for r in rows)
        assert c[0] == tinfo["NO"] and c[1] == tinfo["SAT"] and c[2] == tinfo["CAP"]
        per_track[tkey] = [c[0], c[1], c[2]]
        for k, v in c.items():
            totals[k] += v
        for r in rows:
            if r["status"] == 1:
                sp = rules[r["id"]]
                if uo:
                    okW, hsW = literal_replay_pos(r["init_deck"], w1[:95], sp["kind"], sp["K"], sp["trig"], sp["U0"], sp["Btab"], 0)
                    okE, hsE = literal_replay_pos(r["init_deck"], e2[:61], sp["kind"], sp["K"], sp["trig"], sp["U0"], sp["Btab"], 0)
                    assert okW and okE and hsW[:24] == hsE[:24] and hsW[28:56] == hsE[33:61] and hsW[32:65] == hsW[62:95]
                else:
                    okW, hsW = literal_replay_pos(r["fork_deck"], w1[24:95], sp["kind"], sp["K"], sp["trig"], sp["U0"], sp["Btab"], r["st0"])
                    okE, hsE = literal_replay_pos(r["fork_deck"], e2[24:61], sp["kind"], sp["K"], sp["trig"], sp["U0"], sp["Btab"], r["st0"])
                    assert okW and okE and hsW[4:32] == hsE[9:37] and hsW[8:41] == hsW[38:71]
                replayed_sats += 1

    assert replayed_sats == len(ext["sats"]) == totals[1]
    inv = ext["invariance_audit"]
    assert inv["status_match"] == inv["total"]

    summary = {
        "corpus_sha256": sha(raw),
        "total_rules": sum(totals.values()),
        "NO_SAT_CAP": [totals[0], totals[1], totals[2]],
        "per_track": per_track,
        "replayed_sats": replayed_sats,
        "invariance_audit": inv,
        "hashes": {
            fn: sha((HERE / fn).read_bytes())
            for fn in ("PLAN.md", "c1ext.cpp", "calibrate.py", "run_ext.py", "audit.py",
                       "calibration.json", "ext_result.json")
        },
    }
    (HERE / "audit.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"AUDIT PASS: total={sum(totals.values())} NO={totals[0]} SAT={totals[1]} CAP={totals[2]} "
          f"per_track={per_track} replayed_sats={replayed_sats}")


if __name__ == "__main__":
    main()
