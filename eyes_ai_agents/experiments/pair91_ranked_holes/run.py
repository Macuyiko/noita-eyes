import hashlib
import itertools
import json
import random
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def pair_order(n, mode):
    pairs = list(itertools.combinations(range(n), 2))
    return pairs if mode == "lex" else sorted(pairs, key=lambda pair: pair[::-1])


def decrypt(panels, deck, visible, mode):
    pairs = pair_order(len(deck), mode)
    answer = []
    for panel in panels:
        state = deck[:]
        inputs = []
        for symbol in panel:
            a, b = pairs[visible[symbol]]
            i, j = sorted((state.index(a), state.index(b)))
            if i == 0:
                return None
            inputs.append((i, j))
            state[0], state[i], state[j] = state[i], state[j], state[0]
        answer.append(inputs)
    return answer


def plant(n, observed, mode, lengths, seed):
    rng = random.Random(seed)
    pairs = pair_order(n, mode)
    pair_index = {pair: i for i, pair in enumerate(pairs)}
    visible = sorted(rng.sample(range(len(pairs)), observed))
    labels = {index: label for label, index in enumerate(visible)}
    deck = list(range(n))
    rng.shuffle(deck)
    panels, plaintext = [], []
    for length in lengths:
        state = deck[:]
        panel, inputs = [], []
        for _ in range(length):
            legal = [(i, j, label) for i, j in itertools.combinations(range(1, n), 2)
                     if (label := labels.get(pair_index[tuple(sorted((state[i], state[j])))])) is not None]
            if not legal:
                return None
            i, j, label = rng.choice(legal)
            inputs.append((i, j))
            panel.append(label)
            state[0], state[i], state[j] = state[i], state[j], state[0]
        panels.append(panel)
        plaintext.append(inputs)
    assert decrypt(panels, deck, visible, mode) == plaintext
    return {"panels": panels, "deck": deck, "visible": visible, "inputs": plaintext}


def build(panels, n, observed, mode, known=None):
    pairs = pair_order(n, mode)
    holes = len(pairs) - observed
    model = cp_model.CpModel()
    positions = [model.new_int_var(0, n - 1, f"root{card}") for card in range(n)]
    model.add_all_different(positions)
    root = model.new_int_var(0, n - 1, "pivot")
    model.add_element(root, positions, 0)
    chart = []
    endpoints = []
    for label in range(observed):
        rank = model.new_int_var(label, label + holes, f"rank{label}")
        if chart:
            model.add(chart[-1] < rank)
        if known:
            model.add(rank == known[label])
        chart.append(rank)
        a = model.new_int_var(0, n - 1, f"pair_a{label}")
        b = model.new_int_var(0, n - 1, f"pair_b{label}")
        model.add_allowed_assignments([rank, a, b],
                                      [(j, *pairs[j]) for j in range(label, label + holes + 1)])
        endpoints.append((a, b))

    for panel, symbols in enumerate(panels):
        state = positions[:]
        pivot = root
        for tick, symbol in enumerate(symbols):
            a, b = endpoints[symbol]
            tag = f"{panel}_{tick}"
            pa = model.new_int_var(1, n - 1, "pa" + tag)
            pb = model.new_int_var(1, n - 1, "pb" + tag)
            model.add_element(a, state, pa)
            model.add_element(b, state, pb)
            if tick == len(symbols) - 1:
                continue
            low = model.new_int_var(1, n - 2, "lo" + tag)
            high = model.new_int_var(2, n - 1, "hi" + tag)
            next_pivot = model.new_int_var(0, n - 1, "pivot" + tag)
            other = model.new_int_var(0, n - 1, "other" + tag)
            chooses_a = model.new_bool_var("first" + tag)
            for flag, first, second, pi, pj in (
                (chooses_a, a, b, pa, pb), (chooses_a.Not(), b, a, pb, pa)
            ):
                for lhs, rhs in ((next_pivot, first), (other, second), (low, pi), (high, pj)):
                    model.add(lhs == rhs).only_enforce_if(flag)
            model.add(low < high)
            after = []
            for card, previous in enumerate(state):
                modes = [model.new_bool_var(f"case{which}_{tag}_{card}") for which in range(4)]
                model.add_exactly_one(modes)
                updated = model.new_int_var(0, n - 1, f"pos{tag}_{card}")
                for condition, identity, dest in zip(modes, (next_pivot, other, pivot), (0, low, high)):
                    model.add(identity == card).only_enforce_if(condition)
                    model.add(identity != card).only_enforce_if(condition.Not())
                    model.add(updated == dest).only_enforce_if(condition)
                model.add(updated == previous).only_enforce_if(modes[-1])
                after.append(updated)
            state, pivot = after, next_pivot
    return model, positions, chart


def solve(panels, n, observed, mode, cap, workers, known=None):
    model, positions, chart = build(panels, n, observed, mode, known)
    log = []
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = workers
    solver.parameters.max_time_in_seconds = cap
    solver.parameters.random_seed = 1074
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    solver.log_callback = log.append
    status = solver.solve(model)
    result = {"status": solver.status_name(status), "seconds": solver.wall_time,
              "branches": solver.num_branches, "conflicts": solver.num_conflicts,
              "started_search": any("Starting search" in line for line in log), "log": "".join(log)}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        result["visible"] = [solver.value(rank) for rank in chart]
        result["deck"] = sorted(range(n), key=lambda card: solver.value(positions[card]))
        assert decrypt(panels, result["deck"], result["visible"], mode) is not None
    return result


def check_tiny():
    rng = random.Random(1074)
    results = []
    for mode in ("lex", "colex"):
        generated = plant(5, 8, mode, [8, 7], 1074)
        assert generated is not None
        for panels in (generated["panels"], [[rng.randrange(8) for _ in range(n)] for n in (8, 7)]):
            oracle = any(decrypt(panels, list(deck), visible, mode) is not None
                         for deck in itertools.permutations(range(5))
                         for visible in itertools.combinations(range(10), 8))
            result = solve(panels, 5, 8, mode, 5, 1)
            assert result["status"] in ("OPTIMAL", "INFEASIBLE")
            assert ("deck" in result) == oracle
            results.append([mode, panels, oracle, result["status"]])
    return results


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    corpus = json.loads(raw)
    panels = [corpus["full"][name] for name in corpus["names"]]
    assert sum(map(len, panels)) == 1036
    lengths = [len(panel) - 1 for panel in panels]
    tiny = check_tiny()
    print("tiny oracles complete", flush=True)
    controls = []
    for seed, mode in [(107400, "lex"), (107401, "colex")]:
        source = plant(14, 83, mode, lengths, seed)
        assert source is not None and len(set().union(*map(set, source["panels"]))) == 83
        fit = solve(source["panels"][:7], 14, 83, mode, 20, 16)
        reserve = None
        if "deck" in fit:
            reserve = decrypt(source["panels"][7:], fit["deck"], fit["visible"], mode)
        exact = reserve == source["inputs"][7:]
        controls.append({"seed": seed, "mode": mode, "source": source, "fit": fit, "exact_reserve": exact})
        print("plant", mode, fit["status"], fit["started_search"], fit["branches"], exact, flush=True)
    target = []
    if all(result["exact_reserve"] for result in controls):
        for mode in ("lex", "colex"):
            body = [panel[1:] for panel in panels]
            fit = solve(body[:7], 14, 83, mode, 30, 16)
            reserve = decrypt(body[7:], fit["deck"], fit["visible"], mode) if "deck" in fit else None
            target.append({"mode": mode, "fit": fit, "reserve": reserve})
    result = {"corpus_sha256": hashlib.sha256(raw).hexdigest(),
              "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
              "coordinates": "zero-based, header-inclusive, half-open",
              "prior_exposure": True, "tiny": tiny, "controls": controls, "target": target}
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
