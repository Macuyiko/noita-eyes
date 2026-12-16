import hashlib
import json
import random
from itertools import combinations
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83


def obstruction_intervals(matches, period, dimension):
    """Return inclusive spans with one mismatch beside d same-phase matches."""
    for start in range(len(matches) - dimension * period):
        end = start + dimension * period
        phase = matches[start:end + 1:period]
        if (not phase[0] and all(phase[1:])) or (all(phase[:-1]) and not phase[-1]):
            yield start, end


def lower_bound(matches, period):
    return 1 + max(
        (dimension for dimension in range(1, len(matches))
         if any(obstruction_intervals(matches, period, dimension))),
        default=0,
    )


def exceptions(intervals):
    """Greedy minimum hitting set and matching disjoint-interval certificate."""
    picked, disjoint = [], []
    for start, end in sorted(intervals, key=lambda interval: interval[1]):
        if not picked or start > picked[-1]:
            picked.append(end)
            disjoint.append((start, end))
    return picked, disjoint


def find_taps(phases, dimension):
    # Fix the nonzero constant tap to 1 when possible. Try all other nonzero
    # values if necessary, eliminating only the remaining tap coordinates.
    equations = []
    for phase in phases:
        for i in range(len(phase) - dimension):
            equations.append((phase[i], phase[i + 1:i + dimension], phase[i + dimension]))
    for constant in range(1, Q):
        pivots = {}
        for first, row, rhs in equations:
            line = [*row, (rhs - first * constant) % Q]
            for col in range(dimension - 1):
                factor = line[col]
                if not factor:
                    continue
                if col in pivots:
                    line = [(a - factor * b) % Q for a, b in zip(line, pivots[col])]
                    continue
                pivots[col] = [value * pow(factor, -1, Q) % Q for value in line]
                break
            else:
                if line[-1]:
                    break
        else:
            answer = [0] * (dimension - 1)
            for col, row in sorted(pivots.items(), reverse=True):
                answer[col] = (row[-1] - sum(a * b for a, b in zip(row[:-1], answer))) % Q
            return [constant, *answer]
    return None


def replay(drive, rows, taps, initial):
    state = initial[:]
    outputs = []
    for tick, symbol in enumerate(drive):
        phase = tick % len(rows)
        outputs.append((symbol + sum(a * b for a, b in zip(rows[phase], state))) % Q)
        if phase == len(rows) - 1:
            previous_state = state
            state = [(a + b * state[-1]) % Q for a, b in zip([0, *state[:-1]], taps)]
            previous_final = state[0] * pow(taps[0], -1, Q) % Q
            previous = [(a - b * previous_final) % Q for a, b in zip(state[1:], taps[1:])]
            assert [*previous, previous_final] == previous_state
    return outputs


def run_window(left, right, start, end):
    left, right = left[start:end], right[start:end]
    differences = [(a - b) % Q for a, b in zip(left, right)]
    matches = [v == 0 for v in differences]
    cases = []
    for period in range(1, 17):
        lower = lower_bound(matches, period)
        phases = [differences[phase::period] for phase in range(period)]
        for dimension in range(lower, len(left) + 1):
            taps = find_taps(phases, dimension)
            if taps is not None:
                break
        else:
            raise AssertionError("Any finite trace fits a sufficiently large register")
        rows = [(phase + [0] * dimension)[:dimension] for phase in phases]
        for phase in phases:
            for i in range(len(phase) - dimension):
                assert sum(a * b for a, b in zip(taps, phase[i:i + dimension])) % Q == phase[i + dimension]
        assert replay(right, rows, taps, [1, *([0] * (dimension - 1))]) == left
        assert replay(right, rows, taps, [0] * dimension) == right
        repairs = []
        for d in range(1, lower):
            intervals = list(obstruction_intervals(matches, period, d))
            picked, disjoint = exceptions(intervals)
            assert all(any(a <= tick <= b for tick in picked) for a, b in intervals)
            assert all(b < c for (_, b), (c, _) in zip(disjoint, disjoint[1:]))
            # Exhaustively confirm the hitting optimum on these small windows.
            assert not any(
                all(any(a <= tick <= b for tick in choice) for a, b in intervals)
                for choice in combinations(range(len(left)), len(picked) - 1)
            )
            repairs.append({
                "dimension": d,
                "minimum_input_exceptions_from_certificates": len(picked),
                "disjoint_half_open": [[start + a, start + b + 1] for a, b in disjoint],
                "possible_single_exception": (
                    [start + t for t in range(len(left)) if all(a <= t <= b for a, b in intervals)]
                    if len(picked) == 1 else []
                ),
            })
        cases.append({
            "period": period, "lower": lower, "local_witness_dimension": dimension,
            "taps": taps, "readout_rows": rows, "repairs": repairs,
        })
    return {"half_open": [start, end], "difference": differences, "cases": cases}


def check_plant_controls():
    rng = random.Random(1070)
    for period in range(1, 17):
        for dimension in range(1, 5):
            rows = [[rng.randrange(Q) for _ in range(dimension)] for _ in range(period)]
            taps = [rng.randrange(1, Q), *(rng.randrange(Q) for _ in range(dimension - 1))]
            values = replay([0] * (period * (2 * dimension + 4)), rows, taps, [1, *([0] * (dimension - 1))])
            phases = [values[phase::period] for phase in range(period)]
            assert lower_bound([v == 0 for v in values], period) <= dimension
            assert find_taps(phases, dimension) is not None
            # A nonzero sample followed by d-1 zeros attains the lower bound
            # for any period. One further zero at that phase is impossible.
            sparse = [[0] * dimension for _ in range(period)]
            sparse[0][0] = 1
            sharp = replay([0] * (period * (dimension - 1) + 1), sparse, taps, [1, *([0] * (dimension - 1))])
            assert lower_bound([v == 0 for v in sharp], period) == dimension
            assert find_taps([[1, *([0] * dimension)]], dimension) is None


def main():
    corpus = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(corpus)["full"]
    assert sum(map(len, full.values())) == 1036
    # Positive and negative recurrence controls, including failure of the
    # backward obstruction under a non-invertible one-register update.
    assert lower_bound([False, True, True, True], 1) == 4
    assert lower_bound([True, True, False, True], 2) == 2
    assert lower_bound([False, True, False, True], 2) == 1
    assert replay([0] * 4, [[1]], [1], [1]) == [1] * 4
    state = 1
    singular_outputs = []
    for _ in range(4):
        singular_outputs.append(state)
        state = 0
    assert singular_outputs == [1, 0, 0, 0]
    check_plant_controls()
    windows = [run_window(full["E1"], full["W1"], *span) for span in ((36, 50), (33, 50))]
    receipt = {
        "corpus_sha256": hashlib.sha256(corpus).hexdigest(),
        "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "coordinates": "zero-based, header-inclusive, half-open",
        "corpus_total": 1036, "prior_exposure": True, "field": Q,
        "controls": {"random_plants": 64, "sharp_plants": 64, "impossible_extensions": 64, "seed": 1070},
        "windows": windows,
    }
    (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    for window in windows:
        print(window["half_open"])
        print([(case["lower"], case["local_witness_dimension"]) for case in window["cases"]])
        print([(case["period"], r["dimension"], r["minimum_input_exceptions_from_certificates"])
               for case in window["cases"] for r in case["repairs"]
               if r["minimum_input_exceptions_from_certificates"] > 1])


if __name__ == "__main__":
    main()
