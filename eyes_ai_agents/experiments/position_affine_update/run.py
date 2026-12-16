"""Enumerate rank-driven affine position updates and freeze outer keys."""
import hashlib
import json
import random
from collections import Counter
from pathlib import Path

import numpy as np
from numba import njit, prange, set_num_threads


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
PROSE = ROOT / "experiments/english_grimm_source/en_space.txt"
CONTROLS = ROOT / "experiments/short_lag_resync_audit/controls.json"
P = 83


def sha(data):
    return hashlib.sha256(data).hexdigest()


@njit(parallel=True)
def collisions(rows, lengths, keep):
    result = np.zeros((P-1, P, P), dtype=np.int32)
    for li in prange(P-1):
        lam = li+1
        active = sum(lengths)
        xx = np.empty(active, dtype=np.int32)
        up = np.empty(active, dtype=np.int32)
        drift = np.empty(active, dtype=np.int32)
        selected = np.empty(active, dtype=np.bool_)
        i = 0
        for panel, n in enumerate(lengths):
            multiplier, prefix, clock = 1, 0, 0
            for t in range(n):
                x = rows[panel,t]
                xx[i] = multiplier*x % P
                up[i] = prefix
                drift[i] = clock
                selected[i] = keep[panel,t]
                i += 1
                prefix = (prefix+multiplier*x) % P
                clock = (clock+multiplier) % P
                multiplier = lam*multiplier % P
        for u in range(P):
            base = (xx+u*up) % P
            for w in range(P):
                counts = np.zeros(P*P, dtype=np.uint16)
                last = -1
                value = 0
                for j in range(active):
                    new = (base[j]+w*drift[j]) % P
                    if selected[j] and new != last:
                        idx = P*last+new
                        value += counts[idx]
                        counts[idx] += 1
                    last = new
                result[li,u,w] = value
    return result


def mask(rows, cut):
    seen = set()
    flags = []
    for row in rows:
        marks = []
        for i in range(len(row)):
            prefix = tuple(row[:i+1])
            marks.append(i > 0 and i+cut > 30 and prefix not in seen)
            seen.add(prefix)
        flags.append(marks)
    return flags


def scan(rows, cut):
    marks = mask(rows, cut)
    widths = np.array(list(map(len, rows[:7])), dtype=np.int64)
    packed = np.zeros((7, max(widths)), dtype=np.int64)
    keep = np.zeros_like(packed, dtype=np.bool_)
    for i, (row, valid) in enumerate(zip(rows[:7], marks, strict=False)):
        packed[i,:len(row)], keep[i,:len(row)] = row, valid
    scores = collisions(packed, widths, keep).ravel()
    ranking = np.argsort(-scores, kind="stable")
    best = scores[ranking[0]]
    tops = []
    for index in ranking[:16]:
        lam, remaining = divmod(int(index), P*P)
        u, w = divmod(remaining, P)
        tops.append(dict(key=[lam+1,u,w], score=int(scores[index])))
    return dict(rows=rows, cut=cut, settings=len(scores), score_sha256=sha(scores.astype("<i4").tobytes()),
                ties=int(np.sum(scores == best)), shortlist=tops)


def decode(rows, key):
    lam, u, w = key
    decoded = []
    for raw in rows:
        offset, multiple = 0, 1
        seq = []
        for x in raw:
            seq.append((offset + multiple*x) % P)
            offset = (offset + multiple*(u*x+w)) % P
            multiple = multiple*lam % P
        decoded.append(seq)
    return decoded


def score_pairs(decoded, marks):
    return Counter((a,b) for seq, flags in zip(decoded,marks,strict=True)
                   for a,b,eligible in zip(seq,seq[1:],flags[1:]) if eligible and a != b)


def inspect(record, truth=None):
    rows, cut = record["rows"], record["cut"]
    marks = mask(rows, cut)
    for e in record["shortlist"]:
        z = decode(rows, e["key"])
        train = score_pairs(z[:7], marks[:7])
        test = score_pairs(z[7:], marks[7:])
        assert e["score"] == sum(x*(x-1)//2 for x in train.values())
        e["transfer"] = sum(n*train[p] for p,n in test.items())
        e["key_sha256"] = sha(bytes(e["key"]))
        if truth is not None:
            e["reserved_exact"] = sum(a==b for seq,expected in zip(z[7:],truth[7:],strict=True)
                                      for a,b in zip(seq,expected,strict=True))


def plant(source, lengths, offset, seed, key):
    rng = random.Random(seed)
    alpha = sorted(set(source))
    common = [x for x,_ in Counter(source[:40_000]).most_common(10)]
    chart = [c for c in alpha for _ in range(2)] + common*2 + common[:9]
    assert len(chart) == P
    rng.shuffle(chart)
    lam, u, w = key
    rows, inputs, texts = [], [], []
    for length in lengths:
        text = source[offset:offset+length]
        assert len(text) == length
        offset += length
        deck = list(range(P))
        raw, codes = [], []
        for ch in text:
            r = rng.choice([r for r, c in enumerate(deck)
                            if chart[c] == ch and (not raw or r != raw[-1])])
            raw.append(r)
            codes.append(deck[r])
            deck = [deck[(lam*j+u*r+w) % P] for j in range(P)]
        rows.append(raw)
        inputs.append(codes)
        texts.append(text)
    return rows, dict(key=key, seed=seed, chart=chart, codes=inputs, plaintext=texts,
                      chart_sha256=sha("".join(chart).encode()))


def main():
    set_num_threads(12)
    obj = json.loads(CORPUS.read_bytes())
    names = obj["names"]
    full = [obj["full"][n] for n in names]
    assert list(map(len, full)) == [99,103,118,102,137,124,119,120,114]
    source = " ".join(PROSE.read_text(encoding="utf-8").upper().split())
    cases = {}
    for cut, offset, key in ((0,131_000,[1,23,19]), (1,170_000,[7,58,39])):
        raw, truth = plant(source, [len(r)-cut for r in full], offset, 113500+cut, key)
        record = scan(raw, cut)
        inspect(record, truth["codes"])
        record["truth"] = truth
        cases[f"plant-{cut}"] = record
        print(f"plant-{cut}", record["shortlist"][0], record["ties"], flush=True)
    gate = all(c["shortlist"][0]["key"] == c["truth"]["key"] and c["ties"] == 1 and
               c["shortlist"][0]["reserved_exact"] == sum(map(len, c["rows"][7:])) for c in cases.values())
    if gate:
        controls = json.loads(CONTROLS.read_bytes())[:8]
        assert [c["seed"] for c in controls] == list(range(770000,770008))
        for cut in (0,1):
            options = {f"eyes-{cut}":full, **{f"control-{cut}-{c['seed']}":[c["full"][n] for n in names]
                                             for c in controls}}
            for name, rows in options.items():
                case = scan([r[cut:] for r in rows],cut)
                inspect(case)
                cases[name] = case
                print(name, case["shortlist"][0], case["ties"], flush=True)
    out = dict(gate=gate, hashes={p.name:sha(p.read_bytes()) for p in (CORPUS,PROSE,CONTROLS,Path(__file__))},
               cases=cases)
    (HERE/"result.json").write_text(json.dumps(out,indent=2),encoding="utf-8")


if __name__ == "__main__":
    main()
