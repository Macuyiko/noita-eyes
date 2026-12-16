from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import random

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SIZE = 83


def decode(rows, key):
    hidden, extra = key
    output = []
    for row in rows:
        deck, position = list(range(SIZE)), list(range(SIZE))
        word = []
        for c in row:
            head = position[c]
            if head == hidden:
                return None
            word.append(head)
            before = deck[hidden]
            deck[head], deck[hidden] = before, c
            position[before], position[c] = head, hidden
            a, b = extra[head]
            x, y = deck[a], deck[b]
            deck[a], deck[b] = y, x
            position[x], position[y] = b, a
        output.append(word)
    return output


def pair(rng, hidden, head):
    allowed = [slot for slot in range(SIZE) if slot not in (hidden, head)]
    if rng.random() < .15:
        return allowed[0], allowed[0]
    return tuple(sorted(rng.sample(allowed, 2)))


def random_key(rng, opening):
    hidden = rng.choice([h for h in range(SIZE) if h not in opening])
    return hidden, [pair(rng, hidden, head) for head in range(SIZE)]


def score(word, edges):
    if word is None:
        return -1
    return sum(word[n][t] == word[m][u] for n, t, m, u in edges)


def search(rows, groups, seed):
    rng = random.Random(seed)
    lengths = [2 * len(row) // 3 for row in rows]
    train = [row[:end] for row, end in zip(rows, lengths, strict=True)]
    edges = [(g[0][0], g[0][1], n, t) for g in groups for n, t in g[1:]
             if all(u < lengths[m] for m, u in g)]
    opening = {r[0] for r in rows}
    best, best_key = -1, None
    starts = []
    for _ in range(4):
        hidden, extras = random_key(rng, opening)
        current = score(decode(train, (hidden, extras)), edges)
        start = current
        for i in range(5000):
            head = rng.randrange(SIZE)
            old = extras[head]
            extras[head] = pair(rng, hidden, head)
            trial = score(decode(train, (hidden, extras)), edges)
            temperature = 2.0 * (.05 / 2.0) ** (i / 4999)
            if trial >= current or rng.random() < math.exp((trial - current) / temperature):
                current = trial
                if current > best:
                    best, best_key = current, (hidden, extras[:])
            else:
                extras[head] = old
        starts.append([start, current])
    return dict(key=best_key, best=best, train_edges=len(edges), starts=starts, split=lengths)


def plant(lengths, sizes):
    rng = random.Random(424001)
    hidden, extra = random_key(rng, set())
    active = rng.sample([i for i in range(SIZE) if i != hidden], 30)
    words = [rng.choices(active, k=length) for length in lengths]
    rows = []
    occurrences = defaultdict(list)
    for n, word in enumerate(words):
        deck = list(range(SIZE))
        row = []
        for t, h in enumerate(word):
            row.append(deck[h])
            deck[h], deck[hidden] = deck[hidden], deck[h]
            a, b = extra[h]
            deck[a], deck[b] = deck[b], deck[a]
            occurrences[h].append((n, t))
        rows.append(row)
    for cells in occurrences.values():
        rng.shuffle(cells)
    groups = []
    for size in sorted(sizes, reverse=True):
        h = rng.choice([h for h, cells in occurrences.items() if len(cells) >= size])
        groups.append(occurrences[h][-size:])
        del occurrences[h][-size:]
    assert decode(rows, (hidden, extra)) == words
    return rows, groups, words, (hidden, extra)


def main():
    files = ["data/corpus.json", "experiments/seam_retained/result.json"]
    corpus, prior = [json.loads((ROOT / p).read_bytes()) for p in files]
    names = corpus["names"]
    rows = [corpus["full"][n][1:] for n in names]
    assert sum(map(len, rows)) + len(rows) == 1036
    actual_groups = [[(names.index(n), t) for n, t in group]
                     for group in prior["outcomes"]["retained"]["groups"]]
    planted, groups, truth, source_key = plant(list(map(len, rows)), list(map(len, actual_groups)))
    result = search(planted, groups, 424002)
    words = decode(planted, result["key"])
    got = sum(a == b for word, target, start in zip(words, truth, result["split"], strict=True)
              for a, b in zip(word[start:], target[start:], strict=True))
    total = sum(len(row) - end for row, end in zip(planted, result["split"], strict=True))
    actual = search(rows, actual_groups, 424003) if got * 10 >= total * 9 else None
    print(result["best"], result["train_edges"], got, total, "actual", actual is not None)
    files += ["experiments/physical_swap_anneal/" + p for p in ("PLAN.md", "run.py")]
    hashes = {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files}
    report = dict(hashes=hashes, fixture=dict(rows=planted, groups=groups, truth=truth, key=source_key),
                  result=result, correct=got, total=total, actual=actual)
    (HERE / "result.json").write_text(json.dumps(report, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
