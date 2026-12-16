"""Rank first-word hypotheses without supplied plaintext."""

import argparse
import json
from math import prod
from pathlib import Path
from time import monotonic

from crib import Anchored
from run import (ALPHABET, BOOK, CORPUS, HERE, ROOT, build_control, child_check,
                 normalize_text, parse_heads, read_book, rule, sha)
from solver import Recovery


RESERVE = ("W4", "E5")


def rank_openers(model, vocab):
    root = tuple(range(model.n))
    blank = [-1] * model.n
    seen = {tuple(model.rows["E1"][:16])}
    groups = []
    for panel, row in model.rows.items():
        signature = tuple(row[:16])
        if signature not in seen:
            groups.append((panel, 0, root))
            seen.add(signature)
    lex_order = {word: i for i, word in enumerate(vocab)}
    seeds = []
    for nxt, changes, length in model.words(("E1", 0, root), blank, blank):
        assert nxt is not None
        chart, slots = blank.copy(), blank.copy()
        for c, h in changes:
            chart[c], slots[h] = h, c
        heads = tuple((chart[c] - j * model.s) % model.n
                      for j, c in enumerate(model.rows["E1"][:length - 1]))
        probes = [len(model.words(frontier, chart, slots, 32))
                  for frontier in [nxt, *groups]]
        seeds.append(dict(word="".join(ALPHABET[h] for h in heads),
                          order=lex_order[heads], pins=changes, probes=probes,
                          score=prod(probes), length=length))
    seeds.sort(key=lambda x: (not x["score"], x["score"], x["order"]))
    return seeds, [panel for panel, _, _ in groups]


def oracle_options(row, origins, stride, vocab, pins):
    count = 0
    for word in vocab:
        if len(word) >= len(row):
            continue
        forward = dict(pins)
        backward = {h: c for c, h in pins}
        for i, head in enumerate((*word, 0)):
            label = row[i]
            slot = origins[(head + i * stride) % len(origins)]
            if forward.setdefault(label, slot) != slot or backward.setdefault(slot, label) != label:
                break
        else:
            count += 1
    return count


def check_ranking(rows, stride, trigger, vocab, seeds, groups):
    root = tuple(range(len(trigger)))
    assert oracle_options(rows["E1"], root, stride, vocab, ()) == len(seeds)
    indices = sorted({0, 1, 7, len(seeds) // 2, len(seeds) - 1} & set(range(len(seeds))))
    for index in indices:
        seed = seeds[index]
        position = seed["length"]
        deck = list(root)
        chart = dict(seed["pins"])
        for i, letter in enumerate(seed["word"] + " "):
            assert chart[rows["E1"][i]] == deck[ALPHABET.index(letter)]
            deck = [deck[h] for h in trigger] if letter == " " else deck[stride:] + deck[:stride]
        probes = [(rows["E1"][position:], deck)] + [(rows[p], root) for p in groups]
        expected = [min(32, oracle_options(row, frame, stride, vocab, seed["pins"]))
                    for row, frame in probes]
        assert expected == seed["probes"]
    return 1 + len(indices) * (1 + len(groups))


def blind(rows, stride, trigger, vocab):
    training = {p: row for p, row in rows.items() if p not in RESERVE}
    ranking, groups = rank_openers(Recovery(training, stride, trigger, vocab), vocab)
    audit = check_ranking(training, stride, trigger, vocab, ranking, groups) if ranking else 0
    attempts = []
    for choice in [seed for seed in ranking if seed["score"]][:8]:
        start = monotonic()
        model = Anchored(training, stride, trigger, vocab, choice["pins"])
        key = next(model.search(4_000, 5), None)
        reserve = None
        if key is not None:
            assert all(key[slot] == label for label, slot in choice["pins"])
            assert all(child_check(row, vocab, None, key, stride, trigger) for row in training.values())
            reserve = {p: parse_heads(key, rows[p], stride, trigger) for p in RESERVE}
        attempts.append(dict(word=choice["word"], seconds=monotonic() - start,
                             diag=model.diagnostics(), key=key, reserve=reserve))
        print(choice["word"], choice["probes"], attempts[-1]["diag"], bool(key), flush=True)
    return dict(ranking=ranking, groups=groups, attempts=attempts, oracle_tables=audit)


def evaluate(control, result):
    word = control["sources"]["E1"].split()[0]
    survivors = [seed for seed in result["ranking"] if seed["score"]]
    index = next(i for i, seed in enumerate(survivors) if seed["word"] == word)
    true_seed = survivors[index]
    score = true_seed["score"]
    return dict(word=word, rank=index+1,
                tie=[1+sum(s["score"] < score for s in survivors),
                     sum(s["score"] <= score for s in survivors)],
                baseline=1+sum(s["order"] < true_seed["order"] for s in survivors),
                exact=any(a["key"] == control["chart"] and
                          a["reserve"] == {p: control["tapes"][p] for p in RESERVE}
                          for a in result["attempts"]))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("fixture", choices=("2", "3", "mongean", "inverse"))
    mode = parser.parse_args().fixture
    corpus = json.loads(CORPUS.read_bytes())
    lengths = {p: len(corpus["full"][p])-1 for p in corpus["names"]}
    assert sum(lengths.values()) == 1027 and len(lengths) == 9
    counts = read_book()
    vocab = normalize_text(counts)
    paths = [CORPUS, BOOK, Path(__file__), *(HERE/name for name in
             ("rank.py", "solver.py", "run.py", "crib.py", "RANK_PLAN.md", "PLAN.md"))]
    if mode.isdigit():
        control = build_control(lengths, counts, int(mode))
        rows, stride, trigger = (control[k] for k in ("rows", "stride", "trigger"))
    else:
        paths += [HERE/f"rank{i}.json" for i in "23"]
        assert all(json.loads(p.read_bytes())["evaluation"]["exact"] for p in paths[-2:])
        control = None
        rows = {p: corpus["full"][p][1:] for p in lengths}
        stride = 37 if mode == "mongean" else 31
        trigger = rule(mode, stride)
    result = blind(rows, stride, trigger, vocab)
    status = evaluate(control, result) if control else None
    payload = dict(fixture=control, result=result, evaluation=status,
                   hashes={str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in paths})
    (HERE/f"rank{mode}.json").write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")
    print("Status", len(result["ranking"]), sum(bool(s["score"]) for s in result["ranking"]),
          result["groups"], result["oracle_tables"], status, flush=True)


if __name__ == "__main__":
    main()
