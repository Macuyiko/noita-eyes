import hashlib
import json
import random
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
Q = 83
SPANS = (("W1", 34, 57), ("W1", 64, 87), ("E2", 39, 62), ("E2", 74, 97), ("E1", 34, 50))


def fit_chart(copies, shape, seconds):
    a, b, c, d = shape
    labels = sorted(set().union(*map(set, copies)))
    model = cp_model.CpModel()
    q = {label: model.new_int_var(0, Q - 1, f"q{label}") for label in labels}
    model.add_all_different(q.values())
    model.add(q[copies[0][0]] == 0)
    model.add(q[copies[1][0]] == 1)

    def equation(coefficients, symbols):
        modulus = sum(abs(value) for value in coefficients)
        quotient = model.new_int_var(-modulus, modulus, "")
        model.add(sum(k * q[symbol] for k, symbol in zip(coefficients, symbols)) == Q * quotient)

    for row in zip(*copies):
        equation((a + c - 1, -a, 1, 0, -c), row)
        equation((b + d - 1, -b, 0, 1, -d), row)
    for row in list(zip(*copies[:4]))[len(copies[4]):]:
        equation((d * (a - 1) - c * (b - 1), c * b - d * a, d, -c), row)

    solver = cp_model.CpSolver()
    solver.parameters.max_time_in_seconds = seconds
    solver.parameters.num_search_workers = 16
    status = solver.solve(model)
    chart = {label: solver.value(v) for label, v in q.items()} if status in (cp_model.OPTIMAL, cp_model.FEASIBLE) else None
    if chart is not None:
        chart.update(zip(sorted(set(range(Q)) - chart.keys()), sorted(set(range(Q)) - set(chart.values()))))
    return solver.status_name(status), chart


def make_plant(shape):
    a, b, c, d = shape
    rng = random.Random(1071)
    chart = list(range(Q))
    rng.shuffle(chart)
    copies = [[] for _ in SPANS]
    for tick in range(23):
        u, v, base = (rng.randrange(Q) for _ in range(3))
        v = 0 if 3 <= tick < 16 else v
        for copy, value in zip(copies, [0, u, a * u + c * v, b * u + d * v, v]):
            copy.append(chart[(base + value) % Q])
    copies[-1] = copies[-1][:16]
    return copies


def multiply(A, B):
    return [[sum(a * b for a, b in zip(row, col)) % Q for col in zip(*B)] for row in A]


def inverse(A):
    (a, b), (c, d) = A
    scale = pow((a * d - b * c) % Q, -1, Q)
    return [[d * scale % Q, -b * scale % Q], [-c * scale % Q, a * scale % Q]]


def step(A, state, drive):
    return [(sum(a * b for a, b in zip(row, state)) + add) % Q for row, add in zip(A, drive)]


def verify_replay(copies, shape, chart):
    a, b, c, d = shape
    points = [(0, 0), (1, 0), (a, c), (b, d), (0, 1)]
    assert sorted(chart.values()) == list(range(Q))
    frames, origins = [], []
    for tick, row in enumerate(zip(*copies[:4])):
        difference = [((chart[label] - chart[row[0]]) % Q) for label in row]
        u = difference[1]
        if tick < len(copies[4]):
            v = (chart[copies[4][tick]] - chart[row[0]]) % Q
        elif c:
            v = (difference[2] - a * u) * pow(c, -1, Q) % Q
        else:
            v = (difference[3] - b * u) * pow(d, -1, Q) % Q
        assert [(x * u + y * v) % Q for x, y in points[:4]] == difference
        assert u or v
        frames.append([[u, v], [0, 1] if u else [1, 0]])
        origins.append([(chart[row[0]] - tick) % Q, 0])

    updates = []
    for before, after, first, second in zip(frames, frames[1:], origins, origins[1:]):
        A = multiply(after, inverse(before))
        updates.append((A, step(A, first, [-x for x in second])))
    initials = [step(frames[0], point, origins[0]) for point in points]
    for initial, expected in zip(initials, copies):
        state = initial
        for tick, symbol in enumerate(expected):
            assert (state[0] + tick) % Q == chart[symbol]
            assert (chart[symbol] - state[0]) % Q == tick
            if tick < len(updates):
                A, send = updates[tick]
                next_state = step(A, state, [-x for x in send])
                assert step(inverse(A), [(x + y) % Q for x, y in zip(next_state, send)], [0, 0]) == state
                state = next_state
    return {"input_word": list(range(23)), "initial_states": initials, "updates": updates,
            "final_update": "identity"}


def main():
    corpus = (ROOT / "data/corpus.json").read_bytes()
    full = json.loads(corpus)["full"]
    assert sum(map(len, full.values())) == 1036
    copies = [full[name][start:end] for name, start, end in SPANS]
    assert copies[0][2] != copies[4][2] and copies[0][3] == copies[4][3]
    assert copies[0][3] != copies[1][3]
    rng = random.Random(107102)
    shapes = [(2, 3, 1, -1)]
    while len(shapes) < 64:
        a, b = rng.sample([i for i in range(-6, 7) if i not in (0, 1)], 2)
        shape = (a, b, rng.randint(-4, 4), rng.randint(-4, 4))
        if shape[2:] != (0, 0) and shape not in shapes:
            shapes.append(shape)

    plant = make_plant(shapes[0])
    pstatus, pchart = fit_chart(plant, shapes[0], 5)
    if pchart is not None:
        verify_replay(plant, shapes[0], pchart)
    print("plant", pstatus, flush=True)

    attempts = []
    witness = None
    for shape in shapes:
        status, chart = fit_chart(copies, shape, 1)
        attempts.append([shape, status])
        print(shape, status, flush=True)
        if chart is not None:
            witness = {"shape": shape, "chart": chart, "replay_key": verify_replay(copies, shape, chart)}
            break
    result = {
        "corpus_sha256": hashlib.sha256(corpus).hexdigest(),
        "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "windows": SPANS, "coordinates": "zero-based, header-inclusive, half-open",
        "prior_exposure": True, "plant_status": pstatus, "attempts": attempts, "witness": witness,
    }
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
