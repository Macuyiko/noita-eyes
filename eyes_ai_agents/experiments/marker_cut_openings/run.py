import hashlib
import itertools
import json
import random
import time
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def rotations(row, start, direction, offsets):
    n = len(row) - start
    return [(start + offset, tuple(row[start + (offset + direction*j) % n] for j in range(n)))
            for offset in offsets]


def compare(groups):
    assert len(groups) >= 2 and all(groups)
    best = []
    for width in range(1, min(len(group[0][1]) for group in groups)+1):
        live = {word[:width] for _,word in groups[0]}
        for group in groups[1:]:
            live.intersection_update(word[:width] for _,word in group)
            if not live:
                break
        if not live:
            break
        best = sorted(live)
    pairs = Counter()
    for group in groups:
        pairs.update({word[:2] for _,word in group})
    top = max(pairs.values())
    def describe(word):
        return dict(word=word, starts=[[p for p, rotation in group if rotation[:len(word)] == word]
                                      for group in groups])
    return dict(longest=len(best[0]) if best else 0, longest_words=[describe(w) for w in best],
                best_two_symbol_coverage=top,
                best_two_symbol_words=[describe(w) for w, c in sorted(pairs.items()) if c == top],
                common_two_symbol_words=[describe(w) for w,c in sorted(pairs.items()) if c == len(groups)])


def tiny():
    rng = random.Random(925000)
    for iteration in range(64):
        groups = []
        for panel in range(3):
            n = rng.randrange(4,8)
            row = [rng.randrange(4) for _ in range(n)]
            if iteration % 2 == 0:
                row[:3] = [9,8,7]
            off = rng.randrange(n)
            row = row[off:] + row[:off]
            groups.append(rotations(row, 0, 1, range(n)))
        expected = 0
        for cuts in itertools.product(*groups):
            width = 0
            for codes in zip(*(word for _,word in cuts)):
                if len(set(codes)) != 1:
                    break
                width += 1
            expected = max(expected, width)
        got = compare(groups)
        assert got["longest"] == expected
        if iteration % 2 == 0:
            assert got["longest"] >= 3
    return 64


def main():
    out = HERE / "result.json"
    assert not out.exists()
    corpus = ROOT / "data/corpus.json"
    data = json.loads(corpus.read_bytes())
    names = data["names"]
    rows = [data["full"][name] for name in names]
    assert sum(map(len, rows)) == 1036
    begin = time.monotonic()
    preflight = tiny()
    frames = []
    for frame in [0,1]:
        counts = Counter(c for row in rows for c in row[frame:])
        peer = [(c,) for c in sorted(counts) if c not in (0,27) and counts[c] in (counts[0],counts[27])]
        arbitrary = {d: [rotations(row,frame,d,range(len(row)-frame)) for row in rows] for d in [1,-1]}
        same_panels = {}
        cases = []
        for labels,d,skip in itertools.product([(0,), (27,), (0,27)] + peer,[1,-1],[0,1]):
            groups = []
            selected = []
            for p,row in enumerate(rows):
                n = len(row)-frame
                offsets = sorted({(t-frame+d*(1+skip)) % n for t in range(frame,len(row)) if row[t] in labels})
                if offsets:
                    selected.append(p)
                    groups.append(rotations(row,frame,d,offsets))
            if len(groups) < 2:
                continue
            key = (d, tuple(selected))
            if key not in same_panels:
                same_panels[key] = compare([arbitrary[d][p] for p in selected])
            cases.append(dict(labels=labels, direction=d, skip=skip, panels=[names[p] for p in selected],
                              marker_cuts=compare(groups), arbitrary_cuts=same_panels[key]))
            assert time.monotonic()-begin < 60
        full = {d: compare(groups) for d,groups in arbitrary.items()}
        frames.append(dict(frame=frame, cases=cases, arbitrary_full_panel_set=full))
        print(frame, [(v["labels"],v["direction"],v["skip"],v["marker_cuts"]["longest"],
                       v["marker_cuts"]["best_two_symbol_coverage"]) for v in cases if not set(v["labels"])-{0,27}],
              {d:(v["longest"],len(v["common_two_symbol_words"])) for d,v in full.items()}, flush=True)
    deps = [corpus,HERE/"PLAN.md",HERE/"run.py"]
    out.write_text(json.dumps(dict(frames=frames, tiny_checks=preflight, coordinates="raw0/header-inclusive",
        hashes={p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() for p in deps}),indent=2))


if __name__ == "__main__":
    main()
