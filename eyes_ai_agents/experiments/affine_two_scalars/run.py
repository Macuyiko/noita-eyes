import hashlib
import itertools
import json
from collections import Counter, defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83
G = 2
SPANS = (("W1", 37, 50), ("W1", 67, 80), ("E2", 42, 55), ("E2", 77, 90), ("E1", 37, 50))


def schedules(repeats):
    powers = [pow(G, i, Q) for i in range(Q - 1)]
    assert len(set(powers)) == Q - 1
    by_counts = defaultdict(list)
    for bits in itertools.product((0, 1), repeat=12):
        counts = tuple(sum(bits[i:j]) for i, j in repeats)
        by_counts[counts].append(bits)
    for a, b in itertools.combinations(range(Q - 1), 2):
        for counts, profiles in by_counts.items():
            if all(((j - i) * a + count * (b - a)) % (Q - 1) == 0
                   for (i, j), count in zip(repeats, counts)):
                for bits in profiles:
                    yield tuple(powers[b if bit else a] for bit in bits), (powers[a], powers[b])


def equations(rows, schedule):
    edges = defaultdict(list)
    factor = 1
    for i, (home, *copies) in enumerate(rows):
        for column, label in enumerate(copies[:3]):
            change = tuple(factor * int(j == column) for j in range(3))
            edges[home].append((label, change))
            edges[label].append((home, tuple(-x for x in change)))
        if i < len(schedule):
            factor = factor * schedule[i] % Q
    seen = {}
    components = []
    constraints = set()
    for root in edges:
        if root in seen:
            continue
        seen[root] = (0, 0, 0)
        stack = [root]
        component = [root]
        while stack:
            label = stack.pop()
            for other, change in edges[label]:
                point = tuple((x + y) % Q for x, y in zip(seen[label], change))
                if other in seen:
                    eq = tuple((x - y) % Q for x, y in zip(seen[other], point))
                    if any(eq):
                        constraints.add(eq)
                else:
                    seen[other] = point
                    stack.append(other)
                    component.append(other)
        locations = {label: seen[label] for label in component}
        if len(set(locations.values())) < len(locations):
            return None
        components.append(locations)
    return components, constraints


def candidate_differences(constraints):
    # Normalize the nonzero first difference to 1. The other two must
    # stay different from zero, one, and each other.
    if any(x and not (y or z) for x, y, z in constraints):
        return
    with_b = next(((x, y, z) for x, y, z in constraints if z), None)
    with_a_only = next(((x, y) for x, y, z in constraints if y and not z), None)
    options = range(2, Q)
    if with_a_only:
        x, y = with_a_only
        options = [(-x * pow(y, -1, Q)) % Q]
    for a in options:
        if a in (0, 1):
            continue
        if with_b:
            x, y, z = with_b
            second_options = [(-(x + y * a) * pow(z, -1, Q)) % Q]
        else:
            second_options = range(2, Q)
        for b in second_options:
            if b not in (0, 1, a) and all((x + y * a + z * b) % Q == 0 for x, y, z in constraints):
                yield a, b


def pack(components, a, b):
    projected = []
    for component in components:
        locations = {label: (x + y * a + z * b) % Q for label, (x, y, z) in component.items()}
        if len(set(locations.values())) < len(locations):
            return False, None
        projected.append(locations)
    projected.sort(key=len, reverse=True)
    choices = []
    for i, component in enumerate(projected):
        translations = []
        for base in ([0] if i == 0 else range(Q)):
            values = {label: (pos + base) % Q for label, pos in component.items()}
            mask = sum(1 << pos for pos in values.values())
            translations.append((mask, values))
        choices.append(translations)

    def place(i, used):
        if i == len(choices):
            return {}
        for mask, values in choices[i]:
            if mask & used:
                continue
            result = place(i + 1, used | mask)
            if result is not None:
                return result | values
        return None

    return True, place(0, 0)


def analyze(rows, schedule):
    reduced = equations(rows, schedule)
    if reduced is None:
        return "formal collision", None
    components, constraints = reduced
    cycle_passes = component_passes = 0
    for a, b in candidate_differences(constraints):
        cycle_passes += 1
        local, chart = pack(components, a, b)
        component_passes += local
        if chart is not None:
            return "fit", (a, b, chart)
    if not cycle_passes:
        return "cycle constraints", None
    if not component_passes:
        return "within-component collisions", None
    return "component packing", None


def validate(rows, schedule, fit):
    a, b, chart = fit
    assert len(set(chart.values())) == len(chart)
    scale = 1
    for i, (home, *others) in enumerate(rows):
        diffs = [(chart[sym] - chart[home]) % Q for sym in others[:3]]
        assert diffs == [scale, a * scale % Q, b * scale % Q]
        if i < len(schedule):
            scale = scale * schedule[i] % Q


def main():
    data = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(data)["full"]
    assert sum(map(len, full.values())) == 1036
    rows = list(zip(*(full[panel][start:end] for panel, start, end in SPANS)))
    assert all(len(set(row[:4])) == 4 and row[0] == row[4] for row in rows)
    repeats = [(i, j) for i, row in enumerate(rows) for j in range(i + 1, len(rows)) if row == rows[j]]
    assert repeats == [(3, 10), (5, 8), (7, 11)]
    assert full["W1"][36] != full["E1"][36]

    # Positive controls preserve the same exact tuple repeats, including
    # a plant whose two observed scale values are 1 and 2.
    controls = []
    for scales in [(1,) * 12, (2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 2)]:
        origin = list(range(13))
        for i, j in repeats:
            origin[j] = origin[i]
        samples = []
        factor = 1
        for tick, base in enumerate(origin):
            samples.append(tuple((13 * base + factor * v) % Q for v in (0, 1, 9, 25, 0)))
            if tick < len(scales):
                factor = factor * scales[tick] % Q
        assert [(i, j) for i, row in enumerate(samples) for j in range(i + 1, len(samples))
                if row == samples[j]] == repeats
        status, fit = analyze(samples, scales)
        assert status == "fit"
        validate(samples, scales, fit)
        controls.append([scales, fit])

    statuses = {}
    pairs = Counter()
    for schedule, pair in schedules(repeats):
        pairs[pair] += 1
        if schedule not in statuses:
            status, fit = analyze(rows, schedule)
            if fit is not None:
                validate(rows, schedule, fit)
            statuses[schedule] = (status, fit)
    assert len(pairs) == 81 and sum(pairs.values()) == 1792
    counts = Counter(status for status, _ in statuses.values())
    receipt = {
        "corpus_sha256": hashlib.sha256(data).hexdigest(),
        "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "coordinates": "zero-based, header-inclusive, half-open",
        "spans": SPANS, "prior_exposure": True,
        "controls": controls, "repeats": repeats, "pairs": [[pair, count] for pair, count in pairs.items()],
        "counts": counts, "schedules": [[schedule, status, fit] for schedule, (status, fit) in statuses.items()],
    }
    (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print("unique profiles", len(statuses), "outcomes", counts)


if __name__ == "__main__":
    main()
