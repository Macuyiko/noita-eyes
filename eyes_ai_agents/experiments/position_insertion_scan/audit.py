"""Replay physical decks and independently rank selected exhaustive cases."""
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83
CORPUS = ROOT / "data/corpus.json"
PROSE = ROOT / "experiments/english_grimm_source/en_space.txt"
EULER = ROOT / "experiments/clock_adjacent_palettes/result.json"
PROTECTED = ROOT / "experiments/short_lag_resync_audit/controls.json"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def replay(panel, key):
    a, b, k = key
    identities = list(range(Q))
    out = []
    for x in panel:
        p = (a*x+b) % Q
        picked = identities[p]
        out.append(picked)
        other = identities[:p] + identities[p+1:]
        identities = other[:k] + [picked] + other[k:]
    return out


def eligible(rows, guard):
    prefixes = set()
    flags = []
    for row in rows:
        current = ()
        marked = []
        for t, x in enumerate(row):
            current += (x,)
            marked.append(t > guard and current not in prefixes)
            prefixes.add(current)
        flags.append(marked)
    return flags


def score(rows, flags, key):
    buckets = [Counter(), Counter()]
    decoded = []
    for i, (row, marks) in enumerate(zip(rows, flags, strict=True)):
        z = replay(row, key)
        decoded.append(z)
        for (a, b), active in zip(zip(z[:-1], z[1:], strict=True), marks[1:], strict=True):
            if active and a != b:
                buckets[i >= 7][a, b] += 1
    train, test = buckets
    return sum((n-1)*n//2 for n in train.values()), sum(train[k]*test[k] for k in test), decoded


@njit(parallel=True)
def all_scores(keys, rows, lengths, marks):
    scores = np.zeros(len(keys), dtype=np.int64)
    for i in prange(len(keys)):
        a, b, k = keys[i]
        counts = np.zeros(Q*Q, dtype=np.int16)
        deck = np.empty(Q, dtype=np.int16)
        for p in range(len(lengths)):
            for s in range(Q):
                deck[s] = s
            last = -1
            for t in range(lengths[p]):
                r = (a*rows[p,t]+b) % Q
                value = deck[r]
                if marks[p,t] and last != value:
                    j = Q*last+value
                    scores[i] += counts[j]
                    counts[j] += 1
                if r < k:
                    for s in range(r, k):
                        deck[s] = deck[s+1]
                elif r > k:
                    for s in range(r, k, -1):
                        deck[s] = deck[s-1]
                deck[k] = value
                last = value
    return scores


def full(rows, flags, entries, ties):
    array = np.full((7, max(map(len, rows[:7]))), -1, dtype=np.int64)
    masks = np.zeros(array.shape, dtype=np.bool_)
    lengths = np.array(list(map(len, rows[:7])), dtype=np.int64)
    for i, width in enumerate(lengths):
        array[i,:width] = rows[i]
        masks[i,:width] = flags[i]
    keys = np.array([(a,b,k) for k in range(42) for a in range(1,Q) for b in range(Q)
                     if k != 41 or a < 42], dtype=np.int64)
    assert len(keys) == 282449
    scores = all_scores(keys, array, lengths, masks)
    index = np.argsort(-scores, kind="stable")
    assert [dict(key=keys[i].tolist(), score=int(scores[i])) for i in index[:32]] == [
        dict(key=e["key"], score=e["score"]) for e in entries]
    assert int(np.count_nonzero(scores == scores[index[0]])) == ties


def check_shortlist(rows, case, guard, exhaustive):
    marks = eligible(rows, guard)
    assert len(case["shortlist"]) == 32 and case["settings"] == 282449
    keys = [row["key"] for row in case["shortlist"]]
    assert len(set(map(tuple, keys))) == 32
    for row in case["shortlist"]:
        s, v, _ = score(rows, marks, row["key"])
        assert s == row["score"] and v == row.get("reserve_transfer", row.get("transfer"))
    if exhaustive:
        full(rows, marks, case["shortlist"], case["top_ties"])
    return sha(bytes(value for key in keys for value in key))


def audit_plant(p, text, at):
    assert p["shortlist"][0]["key"] == p["key"] and p["top_ties"] == 1
    assert p["chart_sha256"] == sha("".join(p["chart"]).encode())
    a, b, k = p["key"]
    for raw, codes, plain in zip(p["rows"], p["inputs"], p["plaintext"], strict=True):
        assert plain == text[at:at+len(raw)] == "".join(p["chart"][c] for c in codes)
        at += len(raw)
        assert all(x != y for x, y in zip(raw, raw[1:]))
        assert replay(raw, p["key"]) == codes
        deck = list(range(Q))
        for code, expected in zip(codes, raw, strict=True):
            r = deck.index(code)
            assert pow(a, -1, Q) * (r-b) % Q == expected
            deck.remove(code)
            deck.insert(k, code)
    assert p["shortlist"][0]["correct_reserve"] == sum(map(len, p["rows"][7:]))


def main():
    set_num_threads(8)
    first, second = (HERE / "result.json").read_bytes(), (HERE / "guard.json").read_bytes()
    trial, guarded = json.loads(first), json.loads(second)
    files = [CORPUS, PROSE, EULER, HERE/"run.py", HERE/"scan.cpp", HERE/"scan", HERE/"plant.log", HERE/"target.log"]
    assert {p.name: sha(p.read_bytes()) for p in files} == trial["hashes"]
    assert guarded["result_sha256"] == sha(first)
    assert guarded["controls_sha256"] == sha(PROTECTED.read_bytes())
    assert guarded["producer_sha256"] == sha((HERE/"guard.py").read_bytes())
    data = json.loads(CORPUS.read_bytes())
    names = data["names"]
    raw = [data["full"][n] for n in names]
    assert sum(map(len, raw)) == 1036 and trial["gate"]
    txt = " ".join(PROSE.read_text(encoding="utf-8").upper().split())
    marks = {}
    independent_initial = {"eyes-0", "eyes-1", "plant-0", "plant-1"}
    for name, case in trial["cases"].items():
        if name.startswith("eyes"):
            assert case["rows"] == [r[int(name[-1]):] for r in raw]
        elif name.startswith("plant"):
            cut = int(name[-1])
            assert list(map(len, case["rows"])) == [len(r)-cut for r in raw]
            audit_plant(case, txt, (81000,123000)[cut])
        else:
            assert case["rows"] == json.loads(EULER.read_bytes())["cases"][name]["rows"]
        marks[name] = check_shortlist(case["rows"], case, 0, name in independent_initial)
    variants = {"eyes": raw, "plant": trial["cases"]["plant-0"]["rows"]}
    for fixture in json.loads(PROTECTED.read_bytes()):
        panels = [fixture["full"][n] for n in names]
        for actual, altered in zip(raw, panels, strict=True):
            assert actual[:4] == altered[:4] and actual[-1] == altered[-1]
            assert Counter(actual) == Counter(altered)
            assert Counter(zip(actual,actual[1:])) == Counter(zip(altered,altered[1:]))
        assert raw[6][68:102] == panels[6][68:102] and raw[7][71:105] == panels[7][71:105]
        variants[f"control-{fixture['seed']}"] = panels
    for tag, cases in guarded["cases"].items():
        guard = int(tag)
        assert cases["log_sha256"] == sha((HERE/f"guard-{tag}.log").read_bytes())
        assert set(cases["cases"]) == set(variants)
        for name, record in cases["cases"].items():
            exact = guard == 30 and name in ("eyes", "plant", "control-770009", "control-770030")
            marks[f"{guard}-{name}"] = check_shortlist(variants[name], record, guard, exact)
        prev = cases["previous"]
        assert prev["key"] == trial["cases"]["eyes-0"]["shortlist"][0]["key"]
        assert score(raw, eligible(raw, guard), prev["key"])[:2] == (prev["score"], prev["transfer"])
    receipt = dict(status="PASS", result_sha256=sha(first), guard_sha256=sha(second),
                   full_rankings=8, shortlisted_keys=len(marks)*32, shortcode_hashes=marks,
                   audit_sha256=sha(Path(__file__).read_bytes()))
    (HERE/"audit.json").write_text(json.dumps(receipt, indent=2), encoding="utf-8")
    print({k: v for k, v in receipt.items() if k != "shortcode_hashes"})


if __name__ == "__main__":
    main()
