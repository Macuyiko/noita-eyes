"""Independent audit for experiments/omit_prev_r3 (Part 1 + Part 2)."""
import gzip
import json
import random
from collections import Counter
from pathlib import Path

from part1 import CORPUS_JSON, HERE, N, OPS_BIN, OPS_JSON, dec_omit, deck_from_pos0, sha
from part2 import make_omit_plant
import sys
sys.path.insert(0, str(HERE.parents[1] / "experiments/cluster1_r3_screen"))
from calibrate import build_n1048_G, parse_results, rot
sys.path.insert(0, str(HERE.parents[1] / "experiments/letter_blind_enum"))
import ref


def pos_dec_omit(rows, ext, K, deck0, A, B, j):
    """Independent position-array OMIT_PREV decoder."""
    pos0 = [0] * N
    for sl, c in enumerate(deck0): pos0[c] = sl
    invA = [0] * N; invB = [0] * N
    for i, v in enumerate(A): invA[v] = i
    for i, v in enumerate(B): invB[v] = i
    passed = 0
    for row in rows:
        pos = pos0[:]
        for t in range(ext, len(row)):
            sl = pos[row[t]]
            q = N if t == ext else pos[row[t - 1]]
            if sl == q: return False, passed
            p = sl if sl < q else sl - 1
            if p >= K: return False, passed
            passed += 1
            st = invB if (j is not None and p == j) else invA
            pos = [st[x] for x in pos]
    return True, passed


def main():
    raw = CORPUS_JSON.read_bytes()
    full = json.loads(raw)["full"]
    names = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
    real_rows = [list(full[nm]) for nm in names]
    perm_ctrl = random.Random(125001).sample(range(N), N)
    ctrl_rows = [[perm_ctrl[v] for v in r] for r in real_rows]

    ops_blob = OPS_BIN.read_bytes()
    ops = [list(ops_blob[i:i + N]) for i in range(0, len(ops_blob), N)]

    p1 = json.loads((HERE / "part1_result.json").read_text())
    p2 = json.loads((HERE / "part2_result.json").read_text())
    assert p1["hashes"]["corpus.json"] == p2["hashes"]["corpus.json"] == sha(raw)

    # 1. Replay every Part 1 BEST key independently and confirm depth + failure at next cell
    p1_checked = 0
    for tname, rec in p1["tiers"].items():
        ext = 1 if tname.endswith("_ext") else 0
        K = 64 if "_K64_" in tname else 42
        for dname, rows in (("Eyes", real_rows), ("control", ctrl_rows)):
            info = rec[dname]
            assert info["hits"] == 0
            best_str = info["best_key"]
            parts = [s.split() for s in best_str.split("|")]
            depth = int(parts[0][0])
            assert depth == info["best"]
            s_id = int(parts[2][0])
            var, xi, j = map(int, parts[3])
            pos0 = list(map(int, parts[4]))
            deck = deck_from_pos0(pos0)
            A = ref.rot(s_id)
            B = ref.trigger_perm(A, ops[xi], var) if var >= 0 else A
            ok, passed = pos_dec_omit(rows, ext, K, deck, A, B, j if var >= 0 else None)
            assert not ok and passed == depth, (tname, dname, passed, depth)
            p1_checked += 1

    # 2. Replay all 4 Part 2 plants independently and verify Part 2 Eyes receipt
    plant_specs = [
        ("MONGEAN_s1_K37",   125201, 37, 1,  build_n1048_G("MONGEAN", 1)),
        ("FARO82_s37_K37",   125202, 37, 37, build_n1048_G("FARO82", 37)),
        ("INV83_s3_K27",     125203, 27, 3,  build_n1048_G("INV83", 3)),
        ("REV_TAIL_s31_K27", 125204, 27, 31, build_n1048_G("REV_TAIL", 31)),
    ]
    for (lbl, seed, K, s, B), rec in zip(plant_specs, p2["plants"]):
        pl = make_omit_plant(seed, K, s, B)
        ok, passed = pos_dec_omit([pl["w1_ct"], pl["e2_ct"]], 0, K, pl["deck0"], rot(s), B, 0)
        assert ok and passed == 102 + 117
        assert rec["exact_fork"]

    raw_p2 = gzip.decompress((HERE / "part2_eyes_out.txt.gz").read_bytes())
    assert sha(raw_p2) == p2["eyes"]["out_sha"]
    rows2 = parse_results(raw_p2.decode("ascii"))
    c2 = Counter(r["status"] for r in rows2)
    assert len(rows2) == p2["eyes"]["n_rules"]
    assert c2[1] == p2["eyes"]["sat_count"] and c2[2] == p2["eyes"]["cap_count"]

    audit = {
        "corpus_sha256": sha(raw),
        "part1_best_keys_replayed": p1_checked,
        "part2_NO_SAT_CAP": [c2[0], c2[1], c2[2]],
        "part2_invariance": p2["invariance_100"],
        "hashes": {
            fn: sha((HERE / fn).read_bytes())
            for fn in ("PLAN.md", "lbscan_omit.cpp", "c1omit.cpp", "part1.py", "part2.py",
                       "audit.py", "part1_result.json", "part2_result.json")
        },
    }
    (HERE / "audit.json").write_text(json.dumps(audit, indent=2), encoding="utf-8")
    print(f"OMIT_PREV AUDIT PASS: part1_replayed={p1_checked}, part2=[NO={c2[0]}, SAT={c2[1]}, CAP={c2[2]}]")


if __name__ == "__main__":
    main()
