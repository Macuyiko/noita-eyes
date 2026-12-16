import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = ROOT / "experiments/small_hidden_two_steps/lag.json"
Q = 83
MASK = (1 << Q) - 1


def collect(panels, skip):
    rows = []
    for name, panel in panels.items():
        indexes = defaultdict(list)
        for tick, symbol in enumerate(panel[skip:], skip):
            indexes[symbol].append(tick)
        for symbol, ticks in indexes.items():
            if len(ticks) >= 3:
                rows.append((name, symbol, ticks, tuple(b - a for a, b in zip(ticks, ticks[1:]))))
    return sorted(rows, key=lambda entry: (-len(entry[-1]), max(entry[-1]), entry[0], entry[1]))


def shifts(gaps, a, b, cap):
    support = {}
    for gap in gaps:
        values = {(gap * a + i * (b - a)) % Q for i in range(gap + 1)}
        result = []
        for move in values:
            delta = (-move) % Q
            if delta <= cap - 1:
                result.append(delta)
            elif delta >= Q - cap + 1:
                result.append(delta - Q)
        support[gap] = sorted(result)
    return support


def first_failure(chains, width, legal):
    window = (1 << width) - 1
    for panel, c, ticks, gaps in chains:
        start = window
        trace = [start]
        for gap in gaps:
            options = 0
            for d in legal[gap]:
                if abs(d) >= width:
                    continue
                options |= start << d if d >= 0 else start >> -d
            start = options & window
            trace.append(start)
            if not start:
                return [panel, c, ticks, trace]
    return None


def scan(chains, candidates):
    gaps = {gap for *_, values in chains for gap in values}
    excluded, retained = [], []
    for a, b, low, high, *_ in candidates:
        legal = shifts(gaps, a, b, high)
        failure = first_failure(chains, high, legal)
        if failure:
            excluded.append([a, b, low, high, failure])
            continue
        lower, upper = low, high
        while lower < upper:
            mid = (lower + upper) // 2
            if first_failure(chains, mid, legal):
                lower = mid + 1
            else:
                upper = mid
        previous = first_failure(chains, lower - 1, legal) if lower > low else None
        retained.append([a, b, low, high, lower, previous])
    return excluded, retained


def plant(width, pair, length, seed):
    import random
    rng = random.Random(seed)
    a, b = pair
    x = rng.randrange(Q)
    cells = []
    inputs = []
    for _ in range(length):
        selector = rng.randrange(width)
        cells.append((x + selector) % Q)
        inputs.append(selector)
        x = (x + rng.choice((a, b))) % Q
    return cells, inputs


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(data)["full"]
    assert sum(map(len, full.values())) == 1036
    lag_data = PRIOR.read_bytes()
    lag = json.loads(lag_data)
    assert lag["corpus_sha256"] == hashlib.sha256(data).hexdigest()
    controls = []
    for seed, width, pair in [(108000, 23, (41, 60)), (108001, 40, (40, 43)), (108002, 41, (41, 42))]:
        test, known = plant(width, pair, 137, seed)
        chains = collect({"synthetic": test}, 0)
        values = {g for *_, gaps in chains for g in gaps}
        assert first_failure(chains, width, shifts(values, *pair, width)) is None
        controls.append([seed, width, pair, test, known])
    frames = {}
    for framing, skip in (("ordinary", 0), ("external", 1)):
        chains = collect(full, skip)
        rejected, retained = scan(chains, lag["frames"][framing]["candidates"])
        print(framing, len(chains), "excluded", len(rejected),
              "tightened", sum(new > old for _, _, old, _, new, _ in retained),
              "K23", sum(new <= 23 <= high for _, _, _, high, new, _ in retained),
              "41,42", [line[:5] for line in retained if line[:2] == [41, 42]], flush=True)
        frames[framing] = {"chains": chains, "excluded": rejected, "retained": retained}
    receipt = {"corpus_sha256": hashlib.sha256(data).hexdigest(),
               "source_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
               "prior_sha256": hashlib.sha256(lag_data).hexdigest(),
               "controls": controls, "coordinates": "zero-based, header-inclusive, half-open",
               "prior_exposure": True, "frames": frames}
    (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
