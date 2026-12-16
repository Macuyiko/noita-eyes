"""Run named tiers of the letter-blind enumeration on the Eyes or on the relabelled control.

usage: run.py <eyes|control> <threads> <tier> [<tier> ...]
Each finished tier appends one record to runs.jsonl and keeps its hit file.
A tier name may carry a suffix ':<divisor>' to run only the first 1/divisor of
its seed range (used for the control copies of the large seeded tiers).
"""
import hashlib
import json
import random
import sys
import time

import harness
import ref

HERE = harness.HERE
META = json.loads((HERE / "ops.json").read_text())
NCORE, NALL = META["ncore"], META["n"]
PM_ALL = "df,uf,if,nf,dr,ur,ir,nr"
MSVC_ALL = "im,ij,dm,um,nm,im2,ij2"
ANSI_ALL = "im,dm,um,nm"
MT_ALL = "d3,d2"
PM_TOP = 2147483647          # Park-Miller states 1 .. 2^31-2
U32 = 4294967296


def tiers():
    t = {}
    for ext, tag in ((0, "ord"), (1, "ext")):
        # structured decks, every listed step and trigger action; K=59 covers every smaller width
        t[f"affine_allsteps_K59_{tag}"] = dict(mode="A", decks="affine", clocks="ops", tn=NALL, K=59, ext=ext)
        t[f"named_strides_K59_{tag}"] = dict(mode="A", decks="opsdecks", clocks="rot", tn=NALL, K=59, ext=ext)
    # seeded decks, small seeds, cyclic strides, core actions, wide window, raw 0 enciphered
    for gen, shuf, lo in (("pm", PM_ALL, 1), ("msvc", MSVC_ALL, 0), ("ansi", ANSI_ALL, 0), ("mt", MT_ALL, 0)):
        t[f"{gen}_small_core_K59_ord"] = dict(mode="B", gen=gen, shuf=shuf, seed_lo=lo, seed_hi=1 << 20,
                                              tn=NCORE, K=59, ext=0)
        t[f"{gen}_small_core_K42_ext"] = dict(mode="B", gen=gen, shuf=shuf, seed_lo=lo, seed_hi=1 << 18,
                                              tn=NCORE, K=42, ext=1)
    # seeded decks, full generator state, raw 0 enciphered
    t["pm_all_core_K42_ord"] = dict(mode="B", gen="pm", shuf=PM_ALL, seed_lo=1, seed_hi=PM_TOP, tn=NCORE, K=42, ext=0)
    t["msvc_all_core_K42_ord"] = dict(mode="B", gen="msvc", shuf=MSVC_ALL, seed_lo=0, seed_hi=U32, tn=NCORE, K=42, ext=0)
    t["ansi_all_core_K42_ord"] = dict(mode="B", gen="ansi", shuf=ANSI_ALL, seed_lo=0, seed_hi=U32, tn=NCORE, K=42, ext=0)
    t["mt_2p28_core_K42_ord"] = dict(mode="B", gen="mt", shuf=MT_ALL, seed_lo=0, seed_hi=1 << 28, tn=NCORE, K=42, ext=0)
    return t


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    target, threads, names = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    rows, raw = ref.load_corpus()
    if target == "control":
        perm = random.Random(990001).sample(range(83), 83)
        rows = [[perm[v] for v in r] for r in rows]
    corpus = f"{target}.txt"
    harness.write_corpus(rows, corpus)
    table = tiers()
    for spec in names:
        name, _, div = spec.partition(":")
        kw = dict(table[name])
        if div:
            kw["seed_hi"] = kw["seed_lo"] + (kw["seed_hi"] - kw["seed_lo"]) // int(div)
        out = f"hits_{target}_{name}.txt"
        start = time.time()
        harness.engine(timeout=8 * 3600, corpus=corpus, out=out, threads=threads, **kw)
        hits, stats, best = harness.parse_hits(out)
        record = {"tier": name, "target": target, "args": kw, "threads": threads, "stats": stats,
                  "hits": len(hits), "best": best, "wall_seconds": round(time.time() - start, 1),
                  "corpus_json_sha256": hashlib.sha256(raw).hexdigest(), "ops_sha256": META["sha256"],
                  "scanner_sha256": sha(HERE / "lbscan.cpp"), "hit_file": out}
        with open(HERE / "runs.jsonl", "a", encoding="utf-8") as f:
            f.write(json.dumps(record) + "\n")
        print(name, target, "hits", len(hits), "best", stats.get("best"), "seconds", stats.get("seconds"), flush=True)


if __name__ == "__main__":
    main()
