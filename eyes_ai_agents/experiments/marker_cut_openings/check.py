import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def literal(row, frame, direction, cut):
    prefix = row[frame:cut]
    suffix = row[cut:]
    if direction == 1:
        return suffix + prefix
    return [suffix[0]] + prefix[::-1] + suffix[:0:-1]


def lcp(left, right):
    count = 0
    for a,b in zip(left,right):
        if a != b:
            break
        count += 1
    return count


def compare(rows, frame, direction, starts, saved):
    groups = [[(q, literal(row,frame,direction,q)) for q in offsets]
              for row,offsets in zip(rows,starts,strict=True)]
    best = [(min(max(lcp(word,other) for _,other in group) for group in groups[1:]), word)
            for _,word in groups[0]]
    length = max(n for n,_ in best)
    assert length == saved["longest"]
    expected = {tuple(w[:length]) for n,w in best if n == length} if length else set()
    assert expected == {tuple(x["word"]) for x in saved["longest_words"]}
    coverage = Counter()
    for group in groups:
        for pair in {tuple(seq[:2]) for _,seq in group}:
            coverage[pair] += 1
    assert max(coverage.values()) == saved["best_two_symbol_coverage"]
    assert {p for p,c in coverage.items() if c == len(groups)} == {tuple(x["word"]) for x in saved["common_two_symbol_words"]}
    assert {p for p,c in coverage.items() if c == max(coverage.values())} == {tuple(x["word"]) for x in saved["best_two_symbol_words"]}
    for collection in ["longest_words","common_two_symbol_words","best_two_symbol_words"]:
        for item in saved[collection]:
            target = item["word"]
            assert item["starts"] == [[q for q,seq in group if seq[:len(target)] == target] for group in groups]


def main():
    data = json.loads((HERE/"result.json").read_bytes())
    for name,digest in data["hashes"].items():
        assert sha(ROOT/name) == digest
    corpus = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = [corpus["full"][name] for name in corpus["names"]]
    census = []
    for frame in data["frames"]:
        start = frame["frame"]
        sample = [c for row in rows for c in row[start:]]
        peers = [(c,) for c in range(83) if c not in (0,27) and sample.count(c) in (sample.count(0),sample.count(27))]
        expected = set(itertools.product([(0,),(27,),(0,27)]+peers,[1,-1],[0,1]))
        for case in frame["cases"]:
            labels, d, skip = case["labels"], case["direction"], case["skip"]
            expected.remove((tuple(labels),d,skip))
            panels, starts, words = [], [], []
            for name,row in zip(corpus["names"],rows,strict=True):
                cut_positions = [q for q in range(start,len(row))
                                 if row[start+(q-start-d*(1+skip))%(len(row)-start)] in labels]
                if cut_positions:
                    panels.append(name)
                    words.append(row)
                    starts.append(cut_positions)
            assert panels == case["panels"]
            compare(words,start,d,starts,case["marker_cuts"])
            compare(words,start,d,[range(start,len(row)) for row in words],case["arbitrary_cuts"])
        assert not expected
        for d in [1,-1]:
            result = frame["arbitrary_full_panel_set"][str(d)]
            compare(rows,start,d,[range(start,len(row)) for row in rows],result)
            assert result["longest"] == 2
            assert result["common_two_symbol_words"] == [dict(word=[66,5] if d==1 else [5,66],starts=[[1 if d==1 else 2]]*9)]
        proposed = [v for v in frame["cases"] if not set(v["labels"])-{0,27}]
        assert len(proposed) == 12
        assert all(v["marker_cuts"]["longest"] == 0 for v in proposed)
        assert all(v["arbitrary_cuts"]["longest"] >= 2 for v in proposed)
        census.append(dict(frame=start,checked_cases=len(frame["cases"]),marker_max_shared_symbols=0,
                           all_panel_opening=[66,5], pair_starts=[1]*9))
    audit = dict(status="PASS", census=census, result_sha256=sha(HERE/"result.json"), checker_sha256=sha(HERE/"check.py"))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2))
    print(audit)


if __name__ == "__main__":
    main()
