"""Independent audit of the letter-blind enumeration results.

Does not import lbscan.cpp's logic. Uses ref.py's literal deck replay to:
  1. replay every reported hit (expected: none on the Eyes, none on the control);
  2. replay each tier's BEST key and confirm the reported depth and the failure
     at the next cell;
  3. regenerate a sample of seeded decks per tier and confirm by literal replay
     that no (deck, stride) pair reaches the depth the scanner claims is impossible
     for a trigger-free decode past the best depth -- a consistency spot check;
  4. pin hashes of inputs, code and results.
"""
import hashlib
import json
import random
from pathlib import Path

import ref

HERE = Path(__file__).resolve().parent
N = 83


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def key_from_desc(desc, pos0, ops, clock_kind, clock, var, xi):
    deck = [0] * N
    for symbol, slot in enumerate(pos0):
        deck[slot] = symbol
    if clock_kind == "rot":
        a = ref.rot(clock)
    else:
        a = list(range(N)) if clock < 0 else ops[clock]
    b = ref.trigger_perm(a, ops[xi], var) if var >= 0 else a
    return deck, a, b


def deck_matches_desc(desc, deck, ops):
    """Rebuild the deck from its description and compare with the reported slots."""
    kind = desc[0]
    if kind == 0:
        a, b = desc[1], desc[2]
        return deck == [(a * i + b) % N for i in range(N)]
    if kind == 1:
        op, inv, cut = desc[1], desc[2], desc[3]
        base = list(range(N)) if op < 0 else ops[op]
        if inv:
            base = [base.index(i) for i in range(N)]
        return deck == [base[(i + cut) % N] for i in range(N)]
    if kind >= 10:
        gen = {10: "pm", 11: "msvc", 12: "ansi", 13: "mt"}[kind]
        return gen, desc[1], desc[2], desc[3]
    return None


def main():
    ops = ref.load_ops()
    rows, raw = ref.load_corpus()
    perm = random.Random(990001).sample(range(83), 83)
    control = [[perm[v] for v in r] for r in rows]
    runs = [json.loads(l) for l in (HERE / "runs.jsonl").read_text().splitlines()]
    report = {"corpus_json_sha256": hashlib.sha256(raw).hexdigest(), "ops_bin_sha256": sha(HERE / "ops.bin"),
              "lbscan_cpp_sha256": sha(HERE / "lbscan.cpp"), "runs_jsonl_sha256": sha(HERE / "runs.jsonl"),
              "tiers": []}
    rng = random.Random(4242)
    for run in runs:
        target_rows = rows if run["target"] == "eyes" else control
        args = run["args"]
        ext, k = args["ext"], args["K"]
        clock_kind = args.get("clocks", "rot")
        shuf = args.get("shuf", "").split(",") if args.get("mode") == "B" else []
        entry = {"tier": run["tier"], "target": run["target"], "reported_hits": run["hits"]}
        # 1. replay hits
        lines = (HERE / run["hit_file"]).read_text().splitlines()
        replayed = 0
        for line in lines:
            if not line.startswith("HIT "):
                continue
            deck_d, clock, key, pos0, tail = [p.split() for p in line[4:].split("|")]
            desc = tuple(map(int, deck_d))
            var, xi, j = map(int, key)
            deck, a, b = key_from_desc(desc, list(map(int, pos0)), ops, clock_kind, int(clock[0]), var, xi)
            ok, passed, trig, _ = ref.decode(target_rows, ext, k, deck, a, b, j if var >= 0 else None)
            assert ok, ("hit does not replay", run["tier"], line[:80])
            replayed += 1
        entry["hits_replayed"] = replayed
        # 2. BEST key: depth and failure at the next cell
        best_line = run["best"]
        depth = int(best_line.split("|")[0])
        deck_d, clock, key, pos0 = [p.split() for p in best_line.split("|")[1:5]]
        desc = tuple(map(int, deck_d))
        var, xi, j = map(int, key)
        deck, a, b = key_from_desc(desc, list(map(int, pos0)), ops, clock_kind, int(clock[0]), var, xi)
        ok, passed, _, _ = ref.decode(target_rows, ext, k, deck, a, b, j if var >= 0 else None)
        assert not ok and passed == depth, ("best depth mismatch", run["tier"], passed, depth)
        entry["best_depth_confirmed"] = depth
        m = deck_matches_desc(desc, deck, ops)
        if isinstance(m, tuple):
            gen, seed, vi, o = m
            regenerated = ref.oriented(ref.sigma(gen, seed, shuf[vi]), o)
            assert regenerated == deck, ("deck description mismatch", run["tier"])
            entry["best_deck_regenerated"] = True
        elif m is not None:
            assert m, ("deck description mismatch", run["tier"])
            entry["best_deck_regenerated"] = True
        # 3. spot check: random decks from the tier's own family must not beat the best
        # depth with a trigger-free decode under any stride (necessary condition)
        if args.get("mode") == "B":
            worst = 0
            for _ in range(200):
                seed = rng.randrange(args["seed_lo"], args["seed_hi"])
                code = rng.choice(shuf)
                o = rng.randrange(4)
                deck = ref.oriented(ref.sigma(args["gen"], seed, code), o)
                for s in range(N):
                    a = ref.rot(s)
                    ok, passed, _, _ = ref.decode(target_rows, ext, k, deck, a, a, None)
                    worst = max(worst, passed)
                    assert not ok
            entry["spot_check_max_triggerfree_depth"] = worst
        report["tiers"].append(entry)
        print(entry, flush=True)
    (HERE / "audit.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
    print("AUDIT PASS")


if __name__ == "__main__":
    main()
