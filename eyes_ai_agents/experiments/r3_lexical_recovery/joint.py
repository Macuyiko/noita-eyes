"""Compare shallow joint-consistency ranking with dictionary rank."""

import argparse
import json
from pathlib import Path
from time import monotonic

from crib import Anchored
from rank import RESERVE, check_ranking, rank_openers
from run import (BOOK, CORPUS, HERE, ROOT, build_control, child_check,
                 normalize_text, parse_heads, read_book, rule, sha)
from solver import Recovery


def run_joint(rows, stride, trigger, vocab):
    train = {p: row for p, row in rows.items() if p not in RESERVE}
    started = monotonic()
    seeds, groups = rank_openers(Recovery(train, stride, trigger, vocab), vocab)
    audit = check_ranking(train, stride, trigger, vocab, seeds, groups) if seeds else 0
    survivor = sorted((s for s in seeds if s["score"]), key=lambda s: s["order"])
    scanned = []
    for seed in survivor:
        remaining = 150 - (monotonic() - started)
        if remaining <= 0:
            break
        model = Anchored(train, stride, trigger, vocab, seed["pins"])
        key = next(model.search(64, remaining), None)
        scanned.append(dict(seed, diag=model.diagnostics(), key=key))
        if model.stop == "time_cap":
            break
    complete = len(scanned) == len(survivor) and all(s["diag"]["stop"] != "time_cap" for s in scanned)
    scanned.sort(key=lambda s: (-s["diag"]["peak"], s["order"]))
    print("Scanned", len(scanned), "of", len(survivor), "in", monotonic()-started, flush=True)
    attempts = []
    for seed in scanned[:12] if complete else ():
        model = Anchored(train, stride, trigger, vocab, seed["pins"])
        key = next(model.search(12_000, 12), None)
        reserve = None
        if key is not None:
            assert all(key[h] == c for c, h in seed["pins"])
            assert all(child_check(row, vocab, None, key, stride, trigger) for row in train.values())
            reserve = {p: parse_heads(key, rows[p], stride, trigger) for p in RESERVE}
        attempts.append(dict(word=seed["word"], key=key, reserve=reserve, diag=model.diagnostics()))
        print(seed["word"], model.diagnostics(), bool(key), flush=True)
    return dict(candidates=len(seeds), survivors=len(survivor), oracle_tables=audit,
                complete=complete, scan=scanned, attempts=attempts)


def evaluate(control, result):
    word = control["sources"]["E1"].split()[0]
    matches = [(i, s) for i, s in enumerate(result["scan"], 1) if word == s["word"]]
    if not result["complete"]:
        return dict(word=word, exact=False, complete=False)
    [(rank, seed)] = matches
    depth = seed["diag"]["peak"]
    return dict(word=word, rank=rank, baseline=1+sum(s["order"] < seed["order"] for s in result["scan"]),
                peak=depth, tie=[1+sum(s["diag"]["peak"] > depth for s in result["scan"]),
                                 sum(s["diag"]["peak"] >= depth for s in result["scan"])],
                exact=any(a["key"] == control["chart"] and a["reserve"] == {
                    p: control["tapes"][p] for p in RESERVE} for a in result["attempts"]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=("4", "5", "mongean", "inverse"))
    mode = parser.parse_args().mode
    corpus = json.loads(CORPUS.read_bytes())
    lengths = {p: len(corpus["full"][p])-1 for p in corpus["names"]}
    assert len(lengths) == 9 and sum(lengths.values()) == 1027
    counts = read_book()
    vocab = normalize_text(counts)
    files = ("joint.py", "rank.py", "run.py", "crib.py", "solver.py", "JOINT_PLAN.md", "PLAN.md")
    paths = [CORPUS, BOOK, *(HERE/f for f in files)]
    if mode.isdigit():
        control = build_control(lengths, counts, int(mode))
        rows, stride, trigger = (control[k] for k in ("rows", "stride", "trigger"))
    else:
        paths += [HERE/f"joint{i}.json" for i in "45"]
        assert all(json.loads(p.read_bytes())["evaluation"]["exact"] for p in paths[-2:])
        control = None
        stride = 37 if mode == "mongean" else 31
        trigger = rule(mode, stride)
        rows = {p: corpus["full"][p][1:] for p in lengths}
    outcome = run_joint(rows, stride, trigger, vocab)
    status = evaluate(control, outcome) if control else None
    evidence = dict(fixture=control, outcome=outcome, evaluation=status,
                    hashes={str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in paths})
    (HERE/f"joint{mode}.json").write_text(json.dumps(evidence, separators=(",", ":")), encoding="utf-8")
    print(status, flush=True)


if __name__ == "__main__":
    main()
