"""Tier 2: Broad arbitrary-deck (S_83) Cluster-1 (H5 + W1S) screen of 57,695
compact R3 rules derived from the N1170 core operation catalog (ops.bin).

Runs in deterministic batches (12 threads, nodeCap=100M, secCap=30s per rule),
saves compressed per-rule receipts, verifies every SAT hit with literal deck
replay and full 9-panel check, and runs a 500-rule relabeling invariance audit.
"""
import gzip
import hashlib
import json
import os
import random
import subprocess
import tempfile
import time
from collections import Counter
from pathlib import Path

from calibrate import (
    CORPUS_JSON, HERE, IMAGE, N, OPS_BIN, OPS_JSON, ROOT,
    compose, dec_panel, format_corpus, parse_results, rot, sha,
)

DENSE_CATS = {"faro", "faro82", "mongean", "milk", "josephus", "piles", "pow", "exp"}
NODE_CAP = 100_000_000
SEC_CAP = 30.0
BATCH_SIZE = 3000


def build_tier2_catalog() -> dict[str, list[dict]]:
    blob = OPS_BIN.read_bytes()
    meta = json.loads(OPS_JSON.read_text())
    ops = [tuple(blob[i:i + N]) for i in range(0, len(blob), N)]
    ncore = meta["ncore"]
    names = meta["names"]

    # Tier 2A: K=37, s in 37..46, all 1,493 core ops x 3 forms, universal no-double & non-commuting
    seen_2a = set()
    tier_2a = []
    for s in range(37, 47):
        A = tuple(rot(s))
        for oi in range(ncore):
            X = ops[oi]
            nm = names[oi]
            cat = nm.split()[0]
            for form, B in enumerate((X, tuple(compose(A, X)), tuple(compose(X, A)))):
                if 0 in B[:37] or compose(A, B) == compose(B, A):
                    continue
                key = (s, B)
                if key in seen_2a:
                    continue
                seen_2a.add(key)
                tier_2a.append(dict(tier="2A_allcore_K37", label=f"{nm}|f{form}|s{s}|K37",
                                    cat=cat, K=37, s=s, B=list(B)))

    # Tier 2B: K=27, s in 27..56, all 609 dense core ops x 3 forms, universal no-double, minus seen_2a
    seen_2b = set(seen_2a)
    tier_2b = []
    for s in range(27, 57):
        A = tuple(rot(s))
        for oi in range(ncore):
            nm = names[oi]
            cat = nm.split()[0]
            if cat not in DENSE_CATS:
                continue
            X = ops[oi]
            for form, B in enumerate((X, tuple(compose(A, X)), tuple(compose(X, A)))):
                if 0 in B[:27] or compose(A, B) == compose(B, A):
                    continue
                key = (s, B)
                if key in seen_2b:
                    continue
                seen_2b.add(key)
                tier_2b.append(dict(tier="2B_dense_K27", label=f"{nm}|f{form}|s{s}|K27",
                                    cat=cat, K=27, s=s, B=list(B)))

    # Tier 2C: K=37, s in 37..46, all 609 dense core ops x 3 forms, incidental no-double allowed, minus seen_2a
    seen_2c = set(seen_2a)
    tier_2c = []
    for s in range(37, 47):
        A = tuple(rot(s))
        for oi in range(ncore):
            nm = names[oi]
            cat = nm.split()[0]
            if cat not in DENSE_CATS:
                continue
            X = ops[oi]
            for form, B in enumerate((X, tuple(compose(A, X)), tuple(compose(X, A)))):
                if compose(A, B) == compose(B, A):
                    continue
                key = (s, B)
                if key in seen_2c:
                    continue
                seen_2c.add(key)
                tier_2c.append(dict(tier="2C_dense_incid_K37", label=f"{nm}|f{form}|s{s}|K37",
                                    cat=cat, K=37, s=s, B=list(B)))

    assert len(tier_2a) == 24226 and len(tier_2b) == 25761 and len(tier_2c) == 7708
    return {"2B": tier_2b, "2A": tier_2a, "2C": tier_2c}


def check_full_corpus(init_deck: list[int], corpus: dict, K: int, s: int, B: list[int]) -> dict:
    out = {}
    for nm, seq in corpus.items():
        ok, hs = dec_panel(init_deck, seq[1:], K, s, B)
        out[nm] = dict(ok=ok, decoded=len(hs), total=len(seq) - 1)
    return out


def main():
    raw = CORPUS_JSON.read_bytes()
    full = json.loads(raw)["full"]
    assert sum(map(len, full.values())) == 1036
    w1 = full["W1"][1:]
    e2 = full["E2"][1:]
    rho = random.Random(121202).sample(range(N), N)
    w1_ren = [rho[x] for x in w1]
    e2_ren = [rho[x] for x in e2]

    catalog = build_tier2_catalog()
    total_rules = sum(len(v) for v in catalog.values())
    print(f"Tier 2 catalog built: total={total_rules} ({ {k: len(v) for k, v in catalog.items()} })", flush=True)

    result = {
        "hashes": {
            "corpus.json": sha(raw),
            "c1scan.cpp": sha((HERE / "c1scan.cpp").read_bytes()),
            "ops.bin": sha(OPS_BIN.read_bytes()),
            "PLAN.md": sha((HERE / "PLAN.md").read_bytes()),
            "run_tier2.py": sha(Path(__file__).read_bytes()),
        },
        "total_rules": total_rules,
        "node_cap": NODE_CAP,
        "sec_cap": SEC_CAP,
        "tiers": {},
        "sats": [],
        "caps": [],
        "invariance_audit": {},
    }

    with tempfile.TemporaryDirectory(dir=Path(os.environ["LOCALAPPDATA"]) / "Temp/opencode") as tmp:
        td = Path(tmp)
        (td / "c1scan.cpp").write_bytes((HERE / "c1scan.cpp").read_bytes())

        def run_docker(args, timeout=7200):
            return subprocess.check_output(
                ["docker", "run", "--rm", "--cpus=12", "--mount", f"type=bind,source={tmp},target=/w",
                 "-w", "/w", "--entrypoint", args[0], IMAGE, *map(str, args[1:])],
                text=True, timeout=timeout,
            )

        run_docker(["g++", "-std=c++17", "-O3", "-fopenmp", "c1scan.cpp", "-o", "c1scan"])
        (td / "corpus_eyes").write_text(format_corpus(w1, e2))
        (td / "corpus_ren").write_text(format_corpus(w1_ren, e2_ren))

        inv_sample = []
        rng_inv = random.Random(121205)

        for tkey in ("2B", "2A", "2C"):
            rules = catalog[tkey]
            t_start = time.monotonic()
            all_lines = []
            counts = Counter()
            by_cat = {}
            tier_sats = []
            tier_caps = []
            rule_secs = []

            for off in range(0, len(rules), BATCH_SIZE):
                chunk = rules[off:off + BATCH_SIZE]
                rtxt = "".join(f"{off + i} {r['K']} {r['s']} " + " ".join(map(str, r["B"])) + "\n"
                               for i, r in enumerate(chunk))
                (td / "rules").write_text(rtxt)
                b0 = time.monotonic()
                run_docker(["/w/c1scan", "corpus_eyes", "rules", "out", 2, 1, 1, NODE_CAP, SEC_CAP, 12])
                bwall = time.monotonic() - b0
                out_txt = (td / "out").read_text()
                rows = parse_results(out_txt)
                assert len(rows) == len(chunk)
                all_lines.extend(out_txt.splitlines())

                b_cnt = Counter()
                for row, spec in zip(rows, chunk):
                    st = row["status"]
                    counts[st] += 1
                    b_cnt[st] += 1
                    by_cat.setdefault(spec["cat"], Counter())[st] += 1
                    rule_secs.append(row["seconds"])
                    if st == 1:
                        okW, hsW = dec_panel(row["init_deck"], w1[:95], spec["K"], spec["s"], spec["B"])
                        okE, hsE = dec_panel(row["init_deck"], e2[:61], spec["K"], spec["s"], spec["B"])
                        assert okW and okE and hsW[:24] == hsE[:24] and hsW[28:56] == hsE[33:61] and hsW[32:65] == hsW[62:95]
                        fchk = check_full_corpus(row["init_deck"], full, spec["K"], spec["s"], spec["B"])
                        hit_rec = dict(tier=tkey, id=row["id"], label=spec["label"], cat=spec["cat"],
                                       K=spec["K"], s=spec["s"], B=spec["B"], mw=row["mw"], me=row["me"],
                                       h5_flags=row["h5_flags"], gap_flags=row["gap_flags"],
                                       init_deck=row["init_deck"], full_check=fchk,
                                       nodes=row["nodes"], seconds=round(row["seconds"], 3))
                        tier_sats.append(hit_rec)
                        result["sats"].append(hit_rec)
                    elif st == 2:
                        cap_rec = dict(tier=tkey, id=row["id"], label=spec["label"], cat=spec["cat"],
                                       K=spec["K"], s=spec["s"], fork_surv=row["fork_surv"],
                                       nodes=row["nodes"], seconds=round(row["seconds"], 3))
                        tier_caps.append(cap_rec)
                        result["caps"].append(cap_rec)

                print(f"[{tkey}] batch {off}..{off + len(chunk)}/{len(rules)} ({bwall:.1f}s): "
                      f"NO={b_cnt[0]} SAT={b_cnt[1]} CAP={b_cnt[2]} | cum SAT={counts[1]} CAP={counts[2]}",
                      flush=True)

            # Save compressed per-rule receipt
            receipt_bytes = ("\n".join(all_lines) + "\n").encode("ascii")
            (HERE / f"tier2_{tkey}_out.txt.gz").write_bytes(gzip.compress(receipt_bytes, mtime=0))
            rule_secs.sort()
            wall = time.monotonic() - t_start
            result["tiers"][tkey] = dict(
                n_rules=len(rules),
                wall_seconds=round(wall, 2),
                NO=counts[0],
                SAT=counts[1],
                CAP=counts[2],
                by_cat={k: {str(st): c for st, c in v.items()} for k, v in sorted(by_cat.items())},
                med_rule_sec=round(rule_secs[len(rule_secs) // 2], 4),
                p95_rule_sec=round(rule_secs[int(0.95 * len(rule_secs))], 4),
                max_rule_sec=round(rule_secs[-1], 3),
                out_sha=sha(receipt_bytes),
            )
            print(f"=== TIER {tkey} COMPLETE ({wall:.1f}s): NO={counts[0]} SAT={counts[1]} CAP={counts[2]} "
                  f"med={result['tiers'][tkey]['med_rule_sec']}s max={result['tiers'][tkey]['max_rule_sec']}s ===",
                  flush=True)
            (HERE / "tier2_result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")

            # Add ~170 stratified sample rules (+ any SAT/CAP) for invariance audit
            picks = set(rng_inv.sample(range(len(rules)), min(170, len(rules))))
            for x in tier_sats:
                picks.add(x["id"])
            for x in tier_caps[:50]:
                picks.add(x["id"])
            eyes_map = {r["id"]: r for r in parse_results("\n".join(all_lines))}
            for idx in sorted(picks):
                inv_sample.append((tkey, idx, rules[idx], eyes_map[idx]))

        # Global relabeling invariance audit on the 500+ rule stratified sample
        rtxt = "".join(f"{i} {spec['K']} {spec['s']} " + " ".join(map(str, spec["B"])) + "\n"
                       for i, (_, _, spec, _) in enumerate(inv_sample))
        (td / "rules_inv").write_text(rtxt)
        t0 = time.monotonic()
        run_docker(["/w/c1scan", "corpus_ren", "rules_inv", "out_inv", 2, 1, 1, NODE_CAP, SEC_CAP, 12])
        iwall = time.monotonic() - t0
        irows = parse_results((td / "out_inv").read_text())
        assert len(irows) == len(inv_sample)
        exact_status = exact_nodes = 0
        for r_ren, (_, _, _, r_eye) in zip(irows, inv_sample):
            if r_ren["status"] == r_eye["status"]:
                exact_status += 1
            if (r_ren["status"] == r_eye["status"] and r_ren["fork_surv"] == r_eye["fork_surv"]
                    and r_ren["nodes"] == r_eye["nodes"]):
                exact_nodes += 1
        result["invariance_audit"] = dict(
            n_checked=len(inv_sample),
            exact_status_match=exact_status,
            exact_node_match=exact_nodes,
            wall_seconds=round(iwall, 2),
        )
        print(f"INVARIANCE AUDIT ({iwall:.1f}s): {exact_status}/{len(inv_sample)} status match, "
              f"{exact_nodes}/{len(inv_sample)} exact node match", flush=True)
        (HERE / "tier2_result.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
        print("TIER 2 ALL DONE", flush=True)


if __name__ == "__main__":
    main()
