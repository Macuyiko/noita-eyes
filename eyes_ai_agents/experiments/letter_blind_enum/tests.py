"""Calibration: generator checks, engine-vs-literal cross-check, planted recovery.

No Eyes key search happens here. The Eyes are used only truncated to short
prefixes, where many keys pass, to compare the two implementations.
"""
import ctypes
import json
import random
import sys
from pathlib import Path

import harness
import ref

HERE = Path(__file__).resolve().parent
N = 83
LENGTHS = [99, 103, 118, 102, 137, 124, 119, 120, 114]


def check_generators():
    out = {}
    g = ref.ParkMiller(1)
    for _ in range(10000):
        g.unit()
    assert g.s == 1043618065  # Park and Miller's published check value
    try:
        crt = ctypes.cdll.msvcrt
        for seed in (1, 1234, 20201019):
            crt.srand(seed)
            real = [crt.rand() for _ in range(200)]
            mine = ref.Lcg15(seed, 214013, 2531011)
            assert real == [mine.raw() for _ in range(200)]
        out["msvcrt_rand_matches"] = True
    except (OSError, AttributeError):
        out["msvcrt_rand_matches"] = None
    cases = [("pm", c) for c in ("df", "uf", "if", "nf", "dr", "ur", "ir", "nr")]
    cases += [("msvc", c) for c in ("im", "ij", "dm", "um", "nm", "im2", "ij2")]
    cases += [("ansi", c) for c in ("im", "dm", "um", "nm")]
    cases += [("mt", c) for c in ("d3", "d2")]
    seeds = {"pm": (1, 40), "msvc": (0, 40), "ansi": (0, 40), "mt": (0, 40)}
    extra = {"pm": (2147483600, 2147483647), "msvc": (4294967250, 4294967296),
             "ansi": (4294967250, 4294967296), "mt": (4294967250, 4294967296)}
    checked = 0
    for kind, code in cases:
        for lo, hi in (seeds[kind], extra[kind]):
            text = harness.engine(mode="dump", gen=kind, shuf=code, seed_lo=lo, seed_hi=hi)
            for line in text.splitlines():
                seed, *deck = map(int, line.split())
                assert deck == ref.sigma(kind, seed, code), (kind, code, seed)
                checked += 1
    out["shuffles_compared"] = checked
    return out


def literal_survivors(rows, ext, k, decks, clocks, ops, tn):
    """Every (deck, clock, var, x, j) that literally decodes all rows, plus trigger-free keys."""
    found = set()
    for di, deck in enumerate(decks):
        for cid, a in clocks:
            ok, _, _, _ = ref.decode(rows, ext, k, deck, a, a, None)
            if ok:
                found.add((di, cid, -1, -1, -1))
            for var in range(3):
                for xi in range(tn):
                    b = ref.trigger_perm(a, ops[xi], var)
                    for j in range(k):
                        ok, _, trig, _ = ref.decode(rows, ext, k, deck, a, b, j)
                        if ok and trig:
                            found.add((di, cid, var, xi, j))
    return found


def cross_check(real_rows):
    rng = random.Random(20261124)
    ops = ref.load_ops()
    sample = rng.sample(range(len(ops)), 60)
    sub = [ops[i] for i in sample]
    (HERE / "t_ops.bin").write_bytes(bytes(v for g in sub for v in g))
    report = []
    for case, (ext, k, cut, rotation) in enumerate([(0, 42, 4, True), (1, 42, 6, True),
                                                    (0, 59, 4, False), (1, 59, 5, False),
                                                    (1, 30, 7, True)]):
        rows = [r[:cut + 1] for r in real_rows]
        harness.write_corpus(rows, "t_corpus.txt")
        decks = [rng.sample(range(N), N) for _ in range(40)]
        # make the comparison non-trivial: put the opening symbols inside the window
        for deck in decks:
            want = sorted({r[t] for r in rows for t in range(ext, min(len(r), 3))})
            for slot, symbol in zip(rng.sample(range(k), len(want)), want):
                at = deck.index(symbol)
                deck[at], deck[slot] = deck[slot], deck[at]
        (HERE / "t_decks.bin").write_bytes(bytes(v for d in decks for v in d))
        if rotation:
            ids = rng.sample(range(N), 4)
            clocks = [(s, ref.rot(s)) for s in ids]
            kind = "rot"
        else:
            ids = [-1] + rng.sample(range(len(sub)), 3)
            clocks = [(i, list(range(N)) if i < 0 else sub[i]) for i in ids]
            kind = "ops"
        harness.engine(mode="A", corpus="t_corpus.txt", ops="t_ops.bin", decks="t_decks.bin",
                       clocks=kind, clock_list=",".join(map(str, ids)), ext=ext, K=k,
                       out="t_hits.txt", threads=4)
        hits, stats, _ = harness.parse_hits("t_hits.txt")
        fast = {(h[0][1], h[1], h[2], h[3], h[4]) for h in hits}
        assert len(fast) == len(hits), "duplicate engine hits"
        slow = literal_survivors(rows, ext, k, decks, clocks, sub, len(sub))
        assert fast == slow, (case, len(fast), len(slow), sorted(fast ^ slow)[:5])
        report.append({"ext": ext, "K": k, "cells_per_panel": cut + 1 - ext, "rotation_clocks": rotation,
                       "keys": len(decks) * len(clocks) * 3 * len(sub),
                       "survivors": len(fast),
                       "with_trigger": sum(1 for f in fast if f[2] >= 0)})
        print("cross-check", report[-1], flush=True)
    return report


def same_up_to_renaming(got, want):
    """True when one global slot renaming turns `got` into `want`.

    The window bound can leave room for a shifted or mirrored copy of the same
    cipher, which reads the same text under renamed slots.
    """
    fwd, back = {}, {}
    if [len(r) for r in got] != [len(r) for r in want]:
        return False
    for g_row, w_row in zip(got, want):
        for g, w in zip(g_row, w_row):
            if fwd.setdefault(g, w) != w or back.setdefault(w, g) != g:
                return False
    return True


def make_plain(rng, k, j, ext):
    """Plaintext slot rows with the Eyes' panel lengths and a similar opening tree."""
    def text(n):
        out = []
        while len(out) < n:
            out += [rng.choice([p for p in range(k) if p != j]) for _ in range(rng.randint(1, 9))]
            out.append(j)
        return out[:n]
    a, b = text(24), text(5)
    b2, b3 = b + text(4), None
    b3 = b2 + text(11)
    openings = [a, a, a, b, b2, b, b3, b3, b3]
    firsts = rng.sample([p for p in range(k) if p != j], 9)
    rows = []
    for i, n in enumerate(LENGTHS):
        body = (openings[i] + text(n))[:n - 1]
        rows.append([firsts[i]] + body)
    return rows


def plants():
    rng = random.Random(77001)
    ops = ref.load_ops()
    meta = json.loads((HERE / "ops.json").read_text())
    ncore = meta["ncore"]
    names = meta["names"]
    report = []
    cases = [
        # (label, deck source, clock kind, engine arguments)
        ("affine deck, operation step, full list", "affine", "ops", dict(K=42)),
        ("named deck with cut, stride, full list", "opsdecks", "rot", dict(K=42)),
        ("Park-Miller deck, stride, core list", "pm", "rot", dict(K=42)),
        ("MSVC deck shuffled twice, stride, core list", "msvc", "rot", dict(K=42)),
        ("affine deck, stride, wide window", "affine", "rot", dict(K=59)),
        ("Python shuffle deck, stride, core list", "mt", "rot", dict(K=42)),
    ]
    for index, (label, source, clock_kind, extra) in enumerate(cases):
        for ext in (0, 1):
            k_true = rng.choice([27, 30, 37, 40]) if extra["K"] == 42 else rng.choice([45, 59])
            j = rng.randrange(k_true)
            var = rng.randrange(3)
            full = source in ("affine", "opsdecks")
            tn = len(ops) if full else ncore
            xi = rng.randrange(tn)
            if clock_kind == "rot":
                cid = rng.randrange(1, N)
                a = ref.rot(cid)
            else:
                cid = rng.randrange(400)
                a = ops[cid]
            b = ref.trigger_perm(a, ops[xi], var)
            kw = dict(mode="A", clocks=clock_kind, ext=ext, K=extra["K"], tn=tn,
                      corpus="p_corpus.txt", out="p_hits.txt", threads=12)
            if source == "affine":
                am, bm = rng.randrange(1, N), rng.randrange(N)
                deck = [(am * i + bm) % N for i in range(N)]
                want_deck = (0, am, bm, 0)
                kw.update(decks="affine")
                if clock_kind == "ops":
                    kw.update(clock_list=",".join(map(str, sorted({cid, -1, 5, 900, 20000}))))
            elif source == "opsdecks":
                # A dense operation: the list holds thousands of near-copies of any sparse
                # one, and each near-copy of a planted deck decodes hundreds of cells.
                dense = [i for i in range(ncore) if sum(ops[i][t] == t for t in range(N)) < 8
                         and not names[i].startswith("aff")]
                op, inv, cut = rng.choice(dense), rng.randrange(2), rng.randrange(N)
                base = ops[op]
                if inv:
                    base = [base.index(i) for i in range(N)]
                deck = [base[(i + cut) % N] for i in range(N)]
                want_deck = (1, op, inv, cut)
                kw.update(decks="opsdecks", clock_list=",".join(map(str, sorted({cid, 0, 37}))))
            else:
                codes = {"pm": ["df", "if", "ur"], "msvc": ["im2", "ij"], "mt": ["d3", "d2"]}[source]
                vi, o = rng.randrange(len(codes)), rng.randrange(4)
                top = {"pm": 2147483646, "msvc": 2**32 - 1, "mt": 2**32 - 1}[source]
                seed = rng.randrange(1, top)
                deck = ref.oriented(ref.sigma(source, seed, codes[vi]), o)
                want_deck = (10 + {"pm": 0, "msvc": 1, "mt": 3}[source], seed, vi, o)
                lo = max(1, seed - rng.randrange(150000))
                kw.update(mode="B", gen=source, shuf=",".join(codes), seed_lo=lo, seed_hi=lo + 200000)
            plain = make_plain(rng, k_true, j, ext)
            cipher = ref.encrypt([r[ext:] for r in plain], deck, a, b, j)
            if ext:
                cipher = [[rng.randrange(N)] + c for c in cipher]
            assert [len(c) for c in cipher] == LENGTHS
            harness.write_corpus(cipher, "p_corpus.txt")
            text = harness.engine(**kw)
            hits, stats, _ = harness.parse_hits("p_hits.txt")
            want = (want_deck, cid, var, xi, j)
            got = [(h[0], h[1], h[2], h[3], h[4]) for h in hits]
            assert want in got, (label, ext, want, got[:3], text)
            # Every reported key must literally decode. Selection rule (fixed here, before any
            # target run): keep the keys with the smallest used width. Those must read the
            # planted text. A loose window can also admit approximate keys with wider use.
            narrow = min(h[5] for h in hits)
            loose = 0
            for h in hits:
                d = harness.deck_from_pos0(h[7])
                aa = ref.rot(h[1]) if clock_kind == "rot" else (list(range(N)) if h[1] < 0 else ops[h[1]])
                bb = ref.trigger_perm(aa, ops[h[3]], h[2]) if h[2] >= 0 else aa
                ok, passed, _, slots = ref.decode(cipher, ext, extra["K"], d, aa, bb, h[4] if h[2] >= 0 else None)
                assert ok, (label, ext, h[:5])
                same = same_up_to_renaming(slots, [r[ext:] for r in plain])
                assert same or h[5] > narrow, (label, ext, h[:7])
                loose += not same
            assert narrow == k_true
            # frozen key: recover from seven panels, then decode the last two
            harness.write_corpus(cipher[:7], "p_corpus.txt")
            harness.engine(**kw)
            train, _, _ = harness.parse_hits("p_hits.txt")
            assert want in [(h[0], h[1], h[2], h[3], h[4]) for h in train]
            held = 0
            narrow7 = min(h[5] for h in train)
            for h in train:
                if h[5] != narrow7:
                    continue
                d = harness.deck_from_pos0(h[7])
                aa = ref.rot(h[1]) if clock_kind == "rot" else (list(range(N)) if h[1] < 0 else ops[h[1]])
                bb = ref.trigger_perm(aa, ops[h[3]], h[2])
                ok, passed, _, slots = ref.decode(cipher[7:], ext, extra["K"], d, aa, bb, h[4])
                assert ok and same_up_to_renaming(slots, [r[ext:] for r in plain[7:]])
                held = passed
            report.append({"case": label, "ext": ext, "K_true": k_true, "trigger_slot": j, "form": var,
                           "hits_full": len(hits), "hits_not_the_plant_text": loose,
                           "hits_seven_panels": len(train),
                           "held_out_cells": held, "seconds": stats["seconds"],
                           "pairs": stats["pairs"], "hyps": stats["hyps"]})
            print("plant", report[-1], flush=True)
    return report


def main():
    harness.build()
    rows, _ = ref.load_corpus()
    only_plants = "plants" in sys.argv
    saved = HERE / "calibration.json"
    result = json.loads(saved.read_text()) if only_plants and saved.exists() else {}
    if not only_plants:
        result["generators"] = check_generators()
        print(result, flush=True)
        result["cross_check"] = cross_check(rows)
        (HERE / "calibration.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    result["plants"] = plants()
    (HERE / "calibration.json").write_text(json.dumps(result, indent=1), encoding="utf-8")
    print("CALIBRATION PASS")


if __name__ == "__main__":
    sys.exit(main())
