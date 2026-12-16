import hashlib
import itertools
import json
import sys
from pathlib import Path

from ortools.sat.python import cp_model


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PREV = HERE.parent / "three_slot_tied_recovery"
sys.path.insert(0, str(PREV))

from check import check_set, read, sha


CORPUS = ROOT / "data/corpus.json"
IMAGE = (0, 2, 1, 4, 3)
A, B, LENGTH = 38, 73, 30


def successors(values):
    seen = {}
    answer = []
    for i in range(len(values) - 1, -1, -1):
        x = values[i]
        answer.append(seen.get(x, len(values)))
        seen[x] = i
    return answer[::-1]


def cipher(deck, word, recipe):
    deck = list(deck)
    ciphertext = []
    for u in word:
        h, t, z = 2 * u + 1, 2 * u + 2, recipe[u]
        ciphertext.append(deck[h])
        deck[h], deck[t], deck[z] = deck[z], deck[h], deck[t]
    return ciphertext


def network(model, body, backbone, prefix, recipe=None, known=None):
    n = len(body)
    kind = [[model.new_bool_var(f"{prefix}_kind_{i}_{k}") for k in range(7)] for i in range(n)]
    time = [[model.new_int_var(i, n, f"{prefix}_time_{i}_{s}") for s in range(5)]
            for i in range(n)] + [[n] * 5]
    out = [{} for _ in body]
    into = [[[] for _ in range(5)] for _ in body]
    terminal = []
    for i, again in enumerate(successors(body)):
        model.add_exactly_one(kind[i])
        now, after = time[i:i + 2]
        for u, z in enumerate(backbone):
            h, t = 2 * u + 1, 2 * u + 2
            choose = kind[i][u]
            model.add(now[h] == i).only_enforce_if(choose)
            model.add(after[t] == again).only_enforce_if(choose)
            model.add(now[z] == after[h]).only_enforce_if(choose)
            model.add(now[t] == after[z]).only_enforce_if(choose)
            for s in set(range(5)) - {z, h, t}:
                model.add(now[s] == after[s]).only_enforce_if(choose)
        for s in range(5):
            member = kind[i][s + 2]
            for z in set(range(5)) - {s}:
                model.add(now[z] == after[z]).only_enforce_if(member)
            latest = n - 1 if again == n else again - (1 if s % 2 else 2)
            allowed = list(range(i + 1, latest + 1))
            if again == n:
                allowed.append(n)
            options = []
            for j in allowed:
                flag = model.new_bool_var(f"{prefix}_arc_{i}_{j}_{s}")
                out[i][j, s] = flag
                options.append(flag)
                model.add(now[s] == j).only_enforce_if(flag)
                if j < n:
                    into[j][s].append((i, flag))
                    model.add_implication(flag, kind[j][s + 2])
                    model.add(time[j + 1][s] == again).only_enforce_if(flag)
                else:
                    terminal.append(flag)
            model.add(sum(options) == member)
    for incoming in into:
        model.add_at_most_one(flag for pool in incoming for _, flag in pool)
    model.add(sum(terminal) <= 39)
    if known is not None:
        for i, (u, j) in enumerate(zip(known, successors(known), strict=True)):
            if u < 2:
                model.add(kind[i][u] == 1)
            else:
                model.add(out[i][j, recipe[u]] == 1)
    return kind, out, into


def mirror(model, left, right, n):
    a, x, ix = left
    b, y, iy = right
    for i in range(n):
        r = n - 1 - i
        for k in range(2):
            model.add(a[i][k] == b[r][k])
        for s, t in enumerate(IMAGE):
            model.add(a[i][s + 2] == b[r][t + 2])
            model.add(x[i].get((n, s), 0) == b[r][t + 2] - sum(flag for _, flag in iy[r][t]))
            model.add(y[r].get((n, t), 0) == a[i][s + 2] - sum(flag for _, flag in ix[i][s]))
        for (j, s), flag in x[i].items():
            if j < n:
                model.add(flag == y[n - 1 - j].get((r, IMAGE[s]), 0))
        for (j, t), flag in y[r].items():
            if j < n:
                model.add(flag == x[n - 1 - j].get((i, IMAGE[t]), 0))


def repeat(model, path):
    kinds, arcs, incoming = path
    origin = {i: model.new_int_var(0, LENGTH, f"origin_{i}") for i in range(A, B)}
    for i, value in origin.items():
        root = model.new_bool_var(f"local_root_{i}")
        model.add(root + sum(flag for pool in incoming[i] for p, flag in pool if p >= A) == 1)
        model.add(value == min(i - A, LENGTH)).only_enforce_if(root)
        for (j, _), edge in arcs[i].items():
            if j < B:
                model.add(origin[j] == value).only_enforce_if(edge)
    for k in range(LENGTH):
        i, j = A + k, B + k
        for a, b in zip(kinds[i], kinds[j], strict=True):
            model.add(a == b)
        for d in range(k + 1, LENGTH):
            for s in range(5):
                a, b = arcs[i].get((A + d, s), 0), arcs[j].get((B + d, s), 0)
                if not (isinstance(a, int) and isinstance(b, int)):
                    model.add(a == b)
        chains = [item for pool in incoming[j] for item in pool]
        model.add(sum(flag for p, flag in chains if p >= A) + sum(kinds[j][:2]) == 1)
        for p, flag in chains:
            if A <= p < B:
                model.add(origin[p] == k).only_enforce_if(flag)


def recover(body, left, backbone, sat):
    kind, edges, _ = left
    n = len(body)
    word = [None] * n
    next_uses = {}
    used = set()
    for i, row in enumerate(kind):
        k, = (j for j, flag in enumerate(row) if sat.value(flag))
        if k < 2:
            word[i] = k
        else:
            (j, s), = (key for key, flag in edges[i].items() if sat.value(flag))
            assert k == s + 2
            next_uses[i] = j, s
            used.add(j)
    recipe = list(backbone)
    for i in sorted(next_uses.keys() - used):
        code = len(recipe)
        recipe.append(next_uses[i][1])
        while i < n:
            assert word[i] is None
            word[i] = code
            i, _ = next_uses[i]
    recipe.extend([0] * (41 - len(recipe)))
    assert len(recipe) == 41
    emitted = cipher(range(83), word, recipe)
    forward, reverse = {}, {}
    for u, v in zip(emitted, body, strict=True):
        assert forward.setdefault(u, v) == v and reverse.setdefault(v, u) == u
    forward.update(zip(sorted(set(range(83)) - forward.keys()),
                       sorted(set(range(83)) - reverse.keys()), strict=True))
    panel = {"word": word, "deck": [forward[i] for i in range(83)]}
    replay = check_set({"E2": panel}, recipe, {"E2": body}, [0])
    return {"recipe": recipe, "panel": panel, "replay": replay}


def solve(tag, body, recipe, known=None):
    model = cp_model.CpModel()
    left = network(model, body, recipe[:2], "left", recipe, known)
    r = [IMAGE[z] for z in recipe]
    right = network(model, body[::-1], r[:2], "right", r, known[::-1] if known else None)
    mirror(model, left, right, len(body))
    repeat(model, left)
    sat = cp_model.CpSolver()
    sat.parameters.num_search_workers = 1 if known else 16
    sat.parameters.max_time_in_seconds = 15 if known else 90
    sat.parameters.log_search_progress = True
    sat.parameters.log_to_stdout = False
    log = HERE / (tag + ".log")
    with log.open("x", encoding="utf-8") as out:
        sat.log_callback = out.write
        status = sat.solve(model)
    row = {"status": sat.status_name(status), "seconds": sat.wall_time,
           "variables": len(model.proto.variables), "clauses": len(model.proto.constraints),
           "model_sha256": hashlib.sha256(str(model.proto).encode()).hexdigest(), "log_sha256": sha(log)}
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        row["witness"] = recover(body, left, recipe[:2], sat)
    print(tag, row["status"], round(row["seconds"], 2), flush=True)
    return row


def main():
    old = PREV / "result.json"
    truth = read(old)["cases"][0]["source"]
    deck, word = truth["decks"]["E2"], truth["words"]["E2"]
    rows = read(CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    files = (old, CORPUS, HERE / "PLAN.md", Path(__file__), PREV / "check.py")
    result = {"hashes": {p.relative_to(ROOT).as_posix(): sha(p) for p in files}, "cases": {}}
    for tag, z in (("siblings", 0), ("head_chain", 1), ("tail_chain", 2)):
        recipe = [0, z] + list(itertools.islice(itertools.cycle(range(5)), 39))
        source = cipher(deck, word, recipe)
        check_set({"E2": {"deck": deck, "word": word}}, recipe, {"E2": source}, [0])
        item = result["cases"][tag] = {"source": {"recipe": recipe, "deck": deck, "word": word, "body": source}}
        item["pinned"] = solve(tag + "_pinned", source, recipe, word)
        assert "witness" in item["pinned"]
        item["blind"] = solve(tag + "_blind", source, recipe)
        if "witness" in item["blind"]:
            item["eyes"] = solve(tag + "_eyes", rows["E2"][3:], recipe)
        (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
