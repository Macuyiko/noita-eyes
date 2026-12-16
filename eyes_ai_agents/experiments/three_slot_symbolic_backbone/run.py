import hashlib
import itertools
import json
import re
import subprocess
import time
from pathlib import Path

from pysat.solvers import Solver

from encode import encode


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
SOURCE = HERE.parent / "three_slot_tied_recovery/result.json"
IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"
WINDOW = (38, 73, 30)


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def physical(deck, word, chart):
    state = list(deck)
    line = []
    for u in word:
        h, t, z = 2 * u + 1, 2 * u + 2, chart[u]
        line.append(state[h])
        state[z], state[h], state[t] = state[t], state[z], state[h]
    return line


def recover(body, selected, types, arcs, model):
    count = len(selected)
    third = [next(z for z, flag in enumerate(xs) if flag in model) for xs in selected]
    anon, targets = {}, set()
    word = [None] * len(body)
    for i, row in enumerate(types):
        k, = (j for j, flag in enumerate(row) if flag in model)
        if k < count:
            word[i] = k
        else:
            (j, z), = (pair for pair, flag in arcs[i].items() if flag in model)
            assert z == k - count
            anon[i] = j, z
            targets.add(j)
    for root in sorted(anon.keys() - targets):
        u = len(third)
        third.append(anon[root][1])
        while root < len(body):
            assert word[root] is None
            word[root] = u
            root = anon[root][0]
    assert len(third) <= 41
    third.extend([0] * (41 - len(third)))
    mapping, inverse = {}, {}
    for a, b in zip(physical(range(83), word, third), body, strict=True):
        assert mapping.setdefault(a, b) == b and inverse.setdefault(b, a) == a
    mapping.update(zip(sorted(set(range(83)) - mapping.keys()), sorted(set(range(83)) - inverse.keys()), strict=True))
    record = {"deck": [mapping[k] for k in range(83)], "word": word, "recipe": third}
    verify(record, body)
    return record


def verify(fit, body):
    word, recipe, deck = (fit[k] for k in ("word", "recipe", "deck"))
    assert len(recipe) == 41 and sorted(deck) == list(range(83))
    assert all(0 <= recipe[u] <= 2 * u for u in range(4))
    assert all(0 <= recipe[u] < 9 for u in range(4, 41))
    a, b, length = WINDOW
    assert word[a:a + length] == word[b:b + length]
    book = []
    for u, z in enumerate(recipe):
        h, t = 2 * u + 1, 2 * u + 2
        p = list(range(83))
        p[z], p[h], p[t] = t, z, h
        book.append(p)
    state = deck[:]
    for u, label in zip(word, body, strict=True):
        assert state[2 * u + 1] == label
        state = [state[s] for s in book[u]]
    for u, label in zip(reversed(word), reversed(body), strict=True):
        t = state.index(label)
        assert t >= 2 and t % 2 == 0 and u == (t - 2) // 2
        prev = [None] * 83
        for i, j in enumerate(book[u]):
            prev[j] = state[i]
        state = prev
    assert state == deck


def normal(row):
    names = {}
    return tuple(names.setdefault(x, len(names)) for x in row)


def tiny():
    shapes = list(itertools.product(range(1), range(3), range(5)))
    patterns = {normal(seq) for seq in itertools.product(range(5), repeat=5)}
    legal = {normal(physical(range(9), w, list(chart) + [site]))
             for chart in shapes for site in range(7)
             for w in itertools.product(range(4), repeat=5) if w[0] == w[3]}
    for row in sorted(patterns):
        _, lines, _, _, _ = encode(row, 3, (0, 3, 1), 1)
        with Solver(name="g4", bootstrap_with=lines) as s:
            assert s.solve() == (row in legal)
    return {"labelled_charts": len(shapes), "patterns": len(patterns), "positives": len(legal)}


def trial(tag, body, seconds, known=None, recipe=None):
    nv, lines, types, arcs, attachments = encode(body, 4, WINDOW, 37, known, recipe)
    path, log = (HERE / (tag + suffix) for suffix in (".cnf", ".log"))
    with path.open("x", encoding="ascii", newline="\n") as out:
        out.write(f"p cnf {nv} {len(lines)}\n")
        out.writelines(" ".join(map(str, c)) + " 0\n" for c in lines)
    container = "eyes-symbolic-backbone-" + tag
    args = ["docker", "run", "--rm", "--name", container, "--cpus=12", "--memory=20g",
            "--mount", f"type=bind,source={path},target=/case.cnf,readonly", IMAGE,
            "-c=12", "-solver=k", "-shr-strat=1", "-gshr-strat=-1", "-v=1", f"-t={seconds}", "/case.cnf"]
    start = time.monotonic()
    with log.open("xb") as out:
        try:
            proc = subprocess.run(args, timeout=seconds + 25, stdout=out, stderr=subprocess.STDOUT)
            code = proc.returncode
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "stop", "--time", "3", container], capture_output=True, timeout=15)
            code = None
    text = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text(encoding="utf-8"))
    result = re.findall(r"^s (\w+)\s*$", text, re.M)
    status = result[0] if len(result) == 1 else "UNKNOWN_OUTER"
    assert code == {"SATISFIABLE": 10, "UNSATISFIABLE": 20, "UNKNOWN": 0, "UNKNOWN_OUTER": None}[status]
    row = {"status": status, "seconds": time.monotonic() - start, "variables": nv, "clauses": len(lines),
           "files": {p.name: sha(p) for p in (path, log)}, "command": args}
    if code == 10:
        model = {int(x) for v in text.splitlines() if v.startswith("v ")
                 for x in v[2:].split()} - {0}
        assert len(model) == nv and {abs(x) for x in model} == set(range(1, nv + 1))
        assert all(model.intersection(c) for c in lines)
        row["witness"] = recover(body, attachments, types, arcs, model)
    print(tag, status, round(row["seconds"], 2), flush=True)
    return row


if __name__ == "__main__":
    corpus = read(CORPUS)["full"]
    assert sum(map(len, corpus.values())) == 1036
    truth = read(SOURCE)["cases"][0]["source"]
    chart = [0, 0, 1, 3] + list(itertools.islice(itertools.cycle(range(9)), 37))
    deck, word = truth["decks"]["E2"], truth["words"]["E2"]
    planted = physical(deck, word, chart)
    verify({"deck": deck, "word": word, "recipe": chart}, planted)
    refs = (CORPUS, SOURCE, HERE / "PLAN.md", HERE / "encode.py", Path(__file__))
    result = {"tiny": tiny(), "hashes": {p.relative_to(ROOT).as_posix(): sha(p) for p in refs},
              "source": {"word": word, "chart": chart, "deck": deck, "body": planted}}
    result["pinned"] = trial("pinned", planted, 30, word, chart)
    assert "witness" in result["pinned"]
    result["blind"] = trial("blind", planted, 105)
    (HERE / "control.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    result["eyes"] = trial("eyes", corpus["E2"][3:118], 105)
    (HERE / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
