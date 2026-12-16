"""Test homophonic step-ratio feedback with arbitrary fills of atlas fragments."""

import hashlib
import json
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from numba import njit, set_num_threads

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT))
from experiments.alternating_rank_atlas.run import atlas
from experiments.chart_free_relative_source.run import occurrences, shared_starts, symbolic
from experiments.homophonic_context_source.run import BOOKS, normalize
from experiments.relative_rank_completion.run import evaluate, prepare, search
from experiments.relative_rank_feedback.run import plant

CORPUS = ROOT/"data/corpus.json"
PRIOR = HERE.parent/"chart_free_relative_source/result.json"
ATLAS = HERE.parent/"relative_rank_feedback/result.json"
P = 83
CAP = 2000
INV = np.array([0] + [pow(a, -1, P) for a in range(1, P)])


def sha(data):
    return hashlib.sha256(data).hexdigest()


def dense_mask(rows):
    triples = {tuple(row[t-2:t+1]) for row in rows[:7] for t in range(4, len(row))}
    labels = set(range(P))
    while len(labels) > 32:
        counts = Counter(x for abc in triples for x in set(abc))
        remove = min(labels, key=lambda x: (counts[x], -x))
        labels.remove(remove)
        triples = {abc for abc in triples if remove not in abc}
    return sorted(labels)


def source_cases(rows, prior):
    keys, starts = symbolic(rows, "ratio", 0)
    assert starts == [4]*9
    groups = occurrences(keys, starts)
    output = []
    books = {}
    for lang, path in BOOKS.items():
        for mode in ("letters", "spaces"):
            name = f"{lang}-{mode}"
            source = normalize(path, mode)
            books[name] = source
            text = np.array([ord(c) for c in source], np.int32)
            stored = prior["sources"][f"ratio-{name}"]
            matches = shared_starts(text, max(map(len, keys)), groups, starts)
            assert len(matches) == stored["common_count"]
            assert sha(matches.astype("<i4").tobytes()) == stored["common_sha256"]
            positions = {(int(s),)*9 for s in matches}
            positions.update(tuple(entry["starts"]) for entry in stored["witnesses"])
            for offsets in sorted(positions):
                parts = [source[s:s+len(r)-4] for s, r in zip(offsets, rows, strict=True)]
                assert [len(part)+4 for part in parts] == list(map(len, rows))
                output.append(dict(profile=name, offsets=list(offsets), text=parts))
    return output, books


@njit
def root_screen(codes, characters):
    accepted = np.ones((len(codes), len(characters)), dtype=np.bool_)
    for p, row in enumerate(codes):
        for j, letters in enumerate(characters):
            mapping = np.full(P, -1, np.int32)
            for code, char in zip(row, letters):
                if mapping[code] != -1 and mapping[code] != char:
                    accepted[p, j] = False
                    break
                mapping[code] = char
    return accepted


def screen(rows, charts, mask, cases):
    selected = set(mask)
    cells = [(a, b, c, p, t-4) for p, row in enumerate(rows[:7])
             for t in range(4, len(row)) for a, b, c in [row[t-2:t+1]]
             if {a, b, c} <= selected]
    left, middle, right = np.array([r[:3] for r in cells], np.int16).T
    codes = (charts[:, right] - charts[:, middle]) * INV[(charts[:, middle] - charts[:, left]) % P] % P
    chars = np.array([[ord(case["text"][p][i]) for a, b, c, p, i in cells] for case in cases], np.int32)
    accepted = root_screen(codes, chars)
    mutants = []
    for j, case in enumerate(cases):
        hits = np.flatnonzero(accepted[:, j])
        if not len(hits):
            continue
        train, reserve, triples = prepare(dict(rows=rows, text=case["text"]))
        partial = np.full((len(hits), P), -1, np.int16)
        partial[:, mask] = charts[hits][:, mask]
        solutions, totals = search(partial, triples, CAP)
        for i, (n, hits_count) in enumerate(totals):
            values = solutions[i, :hits_count].tolist()
            status = "MULTIPLE" if hits_count == 2 else "UNKNOWN" if n == CAP else "UNIQUE" if hits_count else "EMPTY"
            mutants.append(dict(atlas_index=int(hits[i]), source=j, status=status, nodes=int(n),
                                charts=values, reserve=[evaluate(q, train, reserve) for q in values]))
    return dict(pinned_cells=len(cells), root_survivors=int(accepted.sum()),
                root_matrix_sha256=sha(accepted.tobytes()), completion=mutants)


def main():
    set_num_threads(12)
    corpus, prior, previous_atlas = (json.loads(path.read_bytes()) for path in (CORPUS, PRIOR, ATLAS))
    rows = [corpus["full"][n] for n in corpus["names"]]
    assert rows == prior["target"] == previous_atlas["target"] and sum(map(len, rows)) == 1036
    charts = np.array(atlas()[0], np.int16)
    assert len(charts) == 443 and sha(charts.astype(np.uint8).tobytes()) == previous_atlas["charts_sha256"]
    cases, books = source_cases(rows, prior)
    masks = {f"raw-{l}": list(range(l, l+32)) for l in (0, 26, 51)}
    masks["dense"] = dense_mask(rows)
    controls = []
    for i, (name, base) in enumerate((("dense", 17), ("raw-51", 123))):
        mask = masks[name]
        q = charts[base].tolist()
        other = sorted(set(range(P))-set(mask))
        ranks = [q[k] for k in other]
        random.Random(114710+i).shuffle(ranks)
        for k, r in zip(other, ranks, strict=True):
            q[k] = r
        assert q not in charts.tolist()
        cipher, truth = plant(books["en-spaces"], rows, q, "ratio", 1, 204000+53000*i, 114720+i)
        case = dict(profile="en-spaces", offsets=truth["source_starts"], text=truth["plaintext"])
        fit = screen(cipher, charts, mask, [case])
        success = any(q == a and e["correct"] == e["covered"] > 0
                      for family in fit["completion"]
                      for a, e in zip(family["charts"], family["reserve"], strict=True))
        controls.append(dict(mask=name, atlas_index=base, rows=cipher, case=case, chart=q, fit=fit, success=success))
        print("control", name, success, fit["root_survivors"], Counter(x["status"] for x in fit["completion"]), flush=True)
    gate = all(c["success"] for c in controls)
    target = {}
    if gate:
        for name, mask in masks.items():
            fit = screen(rows, charts, mask, cases)
            target[name] = fit
            print("target", name, len(cases), fit["pinned_cells"], fit["root_survivors"],
                  Counter(x["status"] for x in fit["completion"]), flush=True)
    pinned = [CORPUS, PRIOR, ATLAS, HERE/"PLAN.md", Path(__file__), *BOOKS.values(),
              HERE.parent/"relative_rank_completion/run.py", HERE.parent/"alternating_rank_atlas/run.py",
              HERE.parent/"chart_free_relative_source/run.py", HERE.parent/"homophonic_context_source/run.py",
              HERE.parent/"relative_rank_feedback/run.py"]
    result = dict(gate=gate, profiles=sorted(books), sources=cases, masks=masks, controls=controls,
                  target=target, charts_sha256=previous_atlas["charts_sha256"],
                  hashes={str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in pinned})
    (HERE/"result.json").write_text(json.dumps(result, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
