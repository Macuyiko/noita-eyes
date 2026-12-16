"""Measure recovery from limited exact slot pins on the lexical plants."""

import argparse
import json
from pathlib import Path
from time import monotonic

from run import HERE, ROOT, normalize_text, parse_heads, read_book, sha
from solver import Recovery


class Anchored(Recovery):
    def __init__(self, rows, s, g, vocabulary, seeds):
        super().__init__(rows,s,g,vocabulary)
        self.seeds = seeds

    def words(self,frontier,chart,slots,limit=None):
        if all(chart[c] == i for c,i in self.seeds):
            return super().words(frontier,chart,slots,limit)
        chart,slots = chart.copy(),slots.copy()
        assigned = []
        for c,i in self.seeds:
            if chart[c] >= 0 and chart[c] != i or slots[i] >= 0 and slots[i] != c:
                return []
            if chart[c] == -1:
                chart[c],slots[i] = i,c
                assigned.append((c,i))
        return [(following,tuple(assigned)+changes,n)
                for following,changes,n in super().words(frontier,chart,slots,limit)]


def pins(case,count):
    tape, ciphertext = case["tapes"]["E1"],case["rows"]["E1"]
    origins = list(range(83))
    s,g = case["stride"],case["trigger"]
    seen = {}
    boundaries = 0
    for i,(h,c) in enumerate(zip(tape,ciphertext,strict=True)):
        assert seen.setdefault(c,origins[h]) == origins[h]
        if h:
            origins = origins[s:]+origins[:s]
        else:
            boundaries += 1
            if boundaries == count:
                break
            origins = [origins[j] for j in g]
    assert boundaries == count and len(seen) == len(set(seen.values()))
    return i+1,sorted(seen.items())


def main():
    p = argparse.ArgumentParser()
    p.add_argument("plant",choices=("0","1"))
    i = p.parse_args().plant
    source = HERE/f"plant{i}.json"
    receipt = json.loads(source.read_bytes())
    c = receipt["fixture"]
    vocab = normalize_text(read_book())
    assert sha(json.dumps(vocab).encode()) == receipt["vocabulary_sha256"]
    train = {p:c["rows"][p] for p in receipt["outcome"]["fitted"]}
    attempts = []
    for words in (1,2,4,8):
        length,clues = pins(c,words)
        start = monotonic()
        solver = Anchored(train,c["stride"],c["trigger"],vocab,clues)
        candidate = next(solver.search(30_000,35),None)
        reserve = None
        if candidate is not None:
            assert all(candidate[h] == x for x,h in clues)
            decoded = {p:parse_heads(candidate,row,c["stride"],c["trigger"]) for p,row in c["rows"].items()}
            assert all(len(decoded[p]) == len(train[p]) for p in train)
            reserve = {p:decoded[p] for p in ("W4","E5")}
        success = candidate == c["chart"] and all(reserve[p] == c["tapes"][p] for p in ("W4","E5"))
        diag = solver.diagnostics()
        attempt = dict(words=words,efirst_body_length=length,pins=clues,seconds=monotonic()-start,
                       diagnostics=diag,candidate=candidate,reserve=reserve,passed=success)
        attempts.append(attempt)
        print(i,words,len(clues),attempt["seconds"],diag,success,flush=True)
        if success:
            break
    paths = (source,Path(__file__),HERE/"CRIB_PLAN.md",HERE/"solver.py",HERE/"run.py")
    result = dict(plant=i,attempts=attempts,hashes={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in paths})
    (HERE/f"crib{i}.json").write_text(json.dumps(result,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
