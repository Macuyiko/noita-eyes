import hashlib
import json
import random
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent / "r3_reflection_distances" / "result.json"
N = 83
WORKERS = 16
SECONDS = 15
PREFIX = 28


def sha(data):
    return hashlib.sha256(data).hexdigest()


def trie(rows):
    edges = [{}]
    paths = []
    for row in rows:
        state = 0
        entered = []
        for symbol in row:
            if symbol not in edges[state]:
                edges[state][symbol] = len(edges)
                edges.append({})
            state = edges[state][symbol]
            entered.append(state)
        paths.append(entered)
    return edges, paths


def plant(template, key, seed):
    s, v, width = key
    rng = random.Random(seed)
    deck = rng.sample(range(N), N)
    edges, paths = trie(template)
    heads = {}
    for outputs in edges:
        for node, head in zip(outputs.values(), rng.sample(range(width), len(outputs)), strict=True):
            heads[node] = head
    inputs = [[heads[node] for node in path] for path in paths]
    rows = []
    for seq in inputs:
        state = deck[:]
        row = []
        for head in seq:
            row.append(state[head])
            lookup = [(j+s) % N if head else (v-j) % N for j in range(N)]
            state = [state[j] for j in lookup]
        rows.append(row)
    return dict(seed=seed, key=key, root=deck, inputs=inputs, rows=rows)


def decode(deck, key, rows):
    s, v, width = key
    result = []
    for row in rows:
        positions = {symbol: i for i, symbol in enumerate(deck)}
        recovered = []
        for symbol in row:
            head = positions[symbol]
            if head >= width:
                break
            recovered.append(head)
            positions = {c: (p-s) % N if head else (v-p) % N for c, p in positions.items()}
        result.append(recovered)
    return result


def add_state(model, node, domains):
    if not node:
        return model.new_constant(0), model.new_constant(0)
    offsets = sorted({b for b, _ in domains})
    signs = sorted({r for _, r in domains})
    return (model.new_int_var_from_domain(cp_model.Domain.from_values(offsets), f"b{node}"),
            model.new_bool_var(f"direction{node}") if len(signs) > 1 else model.new_constant(signs[0]))


def encode(rows, key, fixed_trigger_heads=None):
    s, v, width = key
    model = cp_model.CpModel()
    edges, paths = trie(rows)
    chart = [model.new_int_var(0, N-1, f"q{c}") for c in range(N)]
    model.add_all_different(chart)
    possible = [{(0, 0)}] + [set() for _ in range(1, len(edges))]
    for node, outputs in enumerate(edges):
        for child in outputs.values():
            for b, negative in possible[node]:
                sign = -1 if negative else 1
                if len(outputs) <= width - 1 or width > 1:
                    possible[child].add(((b+sign*s) % N, negative))
                possible[child].add(((b+sign*v) % N, 1-negative))
    states = [add_state(model, i, counts) for i, counts in enumerate(possible)]
    triggers = {}
    for node, outputs in enumerate(edges):
        anchor, negative = states[node]
        for symbol, child in outputs.items():
            nxt, next_negative = states[child]
            head = model.new_int_var(0, width - 1, f"read{child}")
            zero = model.new_bool_var(f"trigger{child}")
            triggers[child] = zero
            model.add(head == 0).only_enforce_if(zero)
            model.add(head >= 1).only_enforce_if(~zero)
            model.add_bool_xor([negative, next_negative, ~zero])
            read_wrap = model.new_bool_var(f"wrap_read{child}")
            model.add(chart[symbol] == anchor + head - N*read_wrap).only_enforce_if(~negative)
            model.add(chart[symbol] == anchor - head + N*read_wrap).only_enforce_if(negative)
            move_wrap = model.new_bool_var(f"wrap_move{child}")
            for enabled, step in ((zero, v), (~zero, s)):
                model.add(nxt == anchor + step - N*move_wrap).only_enforce_if(enabled, ~negative)
                model.add(nxt == anchor - step + N*move_wrap).only_enforce_if(enabled, negative)
        if len(outputs) > 1:
            model.add_at_most_one(triggers[i] for i in outputs.values())
    if fixed_trigger_heads is not None:
        for path, seq in zip(paths, fixed_trigger_heads, strict=True):
            for node, head in zip(path, seq, strict=True):
                model.add(triggers[node] == int(head == 0))
    return model, chart, len(edges)


def fit(tag, key, train, full, fixed_trigger_heads=None):
    model, chart, nodes = encode(train, key, fixed_trigger_heads)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = WORKERS
    solver.parameters.max_time_in_seconds = SECONDS
    solver.parameters.log_search_progress = True
    solver.parameters.log_to_stdout = False
    log = []
    solver.log_callback = log.append
    status = solver.solve(model)
    path = HERE / f"{tag}.log"
    path.write_text("".join(log), encoding="utf-8")
    result = dict(tag=tag, key=key, model_nodes=nodes, model_variables=len(model.proto.variables),
                  model_constraints=len(model.proto.constraints), train_sizes=list(map(len, train)),
                  status=solver.status_name(status), branches=solver.num_branches,
                  conflicts=solver.num_conflicts, time=solver.wall_time,
                  search_started="Starting search at" in "".join(log), log_sha256=sha(path.read_bytes()))
    if status in (cp_model.FEASIBLE, cp_model.OPTIMAL):
        deck = [-1]*N
        for c, coord in enumerate(chart):
            deck[solver.value(coord)] = c
        assert sorted(deck) == list(range(N))
        decoded = decode(deck, key, full)
        assert all(len(p) >= len(t) for p, t in zip(decoded, train, strict=True))
        result.update(deck=deck, decoded=decoded, full_replay=all(
            len(p) == len(r) for p, r in zip(decoded, full, strict=True)))
    print(tag, result["status"], result["time"], result["branches"], result.get("full_replay"), flush=True)
    return result


def main():
    raw = (ROOT / "data/corpus.json").read_bytes()
    observations = list(json.loads(raw)["full"].values())
    assert sum(map(len, observations)) == 1036
    rows = [row[1:] for row in observations]
    prior = PRIOR.read_bytes()
    eligible = {tuple(row[:3]) for row in json.loads(prior)["results"]["external37"]["cases"] if row[-1] == 3}
    plant_keys = [(37, 55, 37), (42, 47, 37), (46, 70, 37)]
    target_keys = [(37, 37, 37), (42, 47, 37), (46, 70, 37)]
    plants = [plant(rows, k, 109400 + i) for i, k in enumerate(plant_keys)]
    outcomes = []
    for i, p in enumerate(plants):
        outcome = fit(f"blind{i}", p["key"], p["rows"], p["rows"])
        if "deck" in outcome:
            outcome["true_deck"] = outcome["deck"] == p["root"]
            outcome["true_inputs"] = outcome["decoded"] == p["inputs"]
        outcomes.append(outcome)
    for i in (0, 1):
        p = plants[i]
        outcome = fit(f"known_flags{i}", p["key"], p["rows"], p["rows"], p["inputs"])
        assert outcome.get("full_replay")
        outcome["true_deck"] = outcome["deck"] == p["root"]
        outcome["true_inputs"] = outcome["decoded"] == p["inputs"]
        outcomes.append(outcome)
    passed = sum(o.get("true_deck", False) and o.get("true_inputs", False) for o in outcomes[:3])
    if passed >= 2:
        for i, k in enumerate(target_keys):
            if k in eligible:
                outcomes.append(fit(f"target{i}", k, rows, rows))
    else:
        # A separate prefix control measures what survives 28 exact shared ticks.
        p = plants[0]
        outcomes.append(fit("prefix_control", p["key"], [r[:PREFIX] for r in p["rows"]], p["rows"]))
    payload = dict(corpus_sha256=sha(raw), source_sha256=sha(Path(__file__).read_bytes()),
                   prior_sha256=sha(prior), coordinates="zero-based, header-inclusive, half-open",
                   model_budget=dict(seconds=SECONDS, workers=WORKERS, prefix=PREFIX),
                   prior_exposure=True, target_gate=passed >= 2, plants=plants, outcomes=outcomes)
    (HERE / "result.json").write_text(json.dumps(payload, separators=(",", ":")), encoding="utf-8")


if __name__ == "__main__":
    main()
