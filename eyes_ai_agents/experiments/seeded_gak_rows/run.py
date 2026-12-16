"""Fixed 64-seed pilot. All target panels previously exposed."""
import hashlib
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parents[1] / "data/corpus.json"
BASE = 1577836800


def key(seed):
    state = [seed]
    for _ in range(30):
        state.append(16807 * state[-1] % 2147483647)
    state.extend(state[:3])

    def draw():
        value = (state[-31] + state[-3]) % 2**32
        state.append(value)
        return value >> 1

    for _ in range(310):
        draw()

    def shuffle(values):
        for i in range(len(values) - 1, 0, -1):
            j = draw() % (i + 1)
            values[i], values[j] = values[j], values[i]
        return values

    return shuffle(list(range(83))), [None] + [
        shuffle(list(range(1, 83))) for _ in range(82)
    ]


def transform(rows, recipe, encrypt=False):
    initial, rules = recipe
    result = []
    for row in rows:
        deck = initial.copy()
        output = []
        for symbol in row:
            head = symbol if encrypt else deck.index(symbol)
            if head == 0:
                return None
            output.append(deck[head] if encrypt else head)
            deck[0], deck[head] = deck[head], deck[0]
            deck = [deck[0]] + [deck[i] for i in rules[head]]
        result.append(output)
    return result


def evaluate(rows, keys, skip):
    rankings = []
    for i, recipe in enumerate(keys):
        decoded = transform(rows[:7], recipe)
        if decoded is not None:
            heads = set().union(*decoded)
            rankings.append((len(heads), i, heads))
    width, index, heads = min(rankings, key=lambda r: r[:2])
    test = transform(rows[7:], keys[index])
    # Secondary descriptive check on the known E4/E5 window, excluding its entry.
    weak_matches = None
    if test is not None:
        e4 = transform([rows[6]], keys[index])[0]
        weak_matches = sum(e4[t-skip] == test[1][t+1-skip] for t in range(58, 90))
    return dict(seed=BASE + index, width=width, legal_train=len(rankings),
                weak_matches_of_32=weak_matches,
                tied=sum(r[0] == width for r in rankings),
                unseen_cells=None if test is None else sum(
                    h not in heads for row in test for h in row))


def main():
    data = json.loads(SOURCE.read_bytes())
    raw = [data["full"][n] for n in data["names"]]
    keys = [key(BASE + i) for i in range(64)]
    report = dict(corpus_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                  code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                  keys_sha256=hashlib.sha256(json.dumps(keys).encode()).hexdigest(),
                  coordinates="zero-based raw; per-row [skip,end)", frames=[])
    for skip in (0, 1):
        rows = [r[skip:] for r in raw]
        plain = [[1 + c % 37 for c in row] for row in rows]
        plant = transform(plain, keys[27], encrypt=True)
        assert transform(plant, keys[27]) == plain
        calibration = evaluate(plant, keys, skip)
        assert calibration["seed"] == BASE + 27 and calibration["tied"] == 1
        target = evaluate(rows, keys, skip)
        controls = []
        for j in range(32):
            labels = list(range(83))
            random.Random(1349000 + j).shuffle(labels)
            controls.append(evaluate([[labels[c] for c in row] for row in rows], keys, skip))
        report["frames"].append(dict(skip=skip, target=target, plant=calibration,
                                     controls=controls))
        print(skip, target, calibration, "controls as compact",
              sum(c["width"] <= target["width"] for c in controls), flush=True)
    (HERE / "result.json").write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
