import json
import re
import subprocess
import time
from pathlib import Path

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool

from check import HERE, ROOT, WINDOWS, check_set, read, replay, sha


IMAGE = "sha256:83981ddbf7a67850fb294a427b309e7dff6259166ac2499073165fa0206c8a06"


def successors(word):
    last = {}
    answer = [len(word)] * len(word)
    for i in reversed(range(len(word))):
        answer[i] = last.get(word[i], len(word))
        last[word[i]] = i
    return answer


def encode(body, recipe, known):
    n = len(body)
    names, cnf = IDPool(), []
    link = [(a + i - 3, b + i - 3) for (_, a), (_, b), length in WINDOWS[:1]
            for i in range(length)]

    def cap(xs, bound=1):
        if len(xs) > bound:
            cnf.extend(CardEnc.atmost(xs, bound, vpool=names, encoding=EncType.seqcounter).clauses)

    def equate(a, b):
        if a and b:
            cnf.extend(([-a, b], [-b, a]))
        elif a or b:
            cnf.append([-(a or b)])

    def after(sequence, mirror):
        ids = lambda *key: names.id((mirror, *key))
        kinds = [[ids("kind", i, k) for k in range(4)] for i in range(n)]
        times = [[{t: ids("time", i, s, t) for t in range(i, n + 1)} for s in range(3)]
                 for i in range(n + 1)]
        incoming = [[[] for _ in range(3)] for _ in range(n)]
        ends = [[] for _ in range(3)]
        arcs = [{} for _ in range(n)]
        side = (0, 2, 1) if mirror else (0, 1, 2)
        for i, jump in enumerate(successors(sequence)):
            typ = kinds[i]
            cnf.append(typ)
            cap(typ)
            before, nxt = times[i:i + 2]
            for slot in before:
                options = list(slot.values())
                cnf.append(options)
                cap(options)
            parent = typ[0]
            cnf.extend(([-parent, before[1][i]], [-parent, nxt[2][jump]]))
            for a, b in ((0, 1), (2, 0)):
                cnf.extend([-parent, -lit, before[a][j]] for j, lit in nxt[b].items())
            for s in range(3):
                member = typ[s + 1]
                for other in set(range(3)) - {s}:
                    cnf.extend([-member, -lit, before[other][j]] for j, lit in nxt[other].items())
                eligible = list(range(i + 1, min(n, jump - (s != 1) if jump < n else n)))
                if jump == n:
                    eligible.append(n)
                options = []
                for j in eligible:
                    arc = arcs[i][j, s] = ids("arc", i, s, j)
                    options.append(arc)
                    cnf.extend(([-arc, member], [-arc, before[s][j]]))
                    if j == n:
                        ends[s].append(arc)
                    else:
                        incoming[j][s].append(arc)
                        cnf.extend(([-arc, kinds[j][s + 1]], [-arc, times[j + 1][s][jump]]))
                cnf.append([-member, *options])
        cnf.extend([list(slot.values()) for slot in times[n]])
        for ins in incoming:
            cap([a for group in ins for a in group])
        for s, options in enumerate(ends):
            cap(options, recipe[1:].count(side[s]))
        if known is not None:
            word = known[::-1] if mirror else known
            for i, (u, j) in enumerate(zip(word, successors(word), strict=True)):
                if u == 0:
                    cnf.append([kinds[i][0]])
                else:
                    cnf.append([arcs[i][j, side[recipe[u]]]])
        return kinds, arcs, incoming

    kinds, arcs, ins = after(body, False)
    rev_kinds, rev_arcs, rev_ins = after(body[::-1], True)
    slots = (0, 2, 1)
    for i in range(n):
        r = n - 1 - i
        equate(kinds[i][0], rev_kinds[r][0])
        for s, v in enumerate(slots):
            equate(kinds[i][s + 1], rev_kinds[r][v + 1])
            for j in range(i + 1, n):
                equate(arcs[i].get((j, s)), rev_arcs[n - 1 - j].get((r, v)))
            for term, typ, arrivals in (
                (arcs[i].get((n, s)), rev_kinds[r][v + 1], rev_ins[r][v]),
                (rev_arcs[r].get((n, v)), kinds[i][s + 1], ins[i][s]),
            ):
                if term:
                    cnf.extend(([-term, typ], *([-term, -a] for a in arrivals)))
                cnf.append([-typ, *arrivals, *([term] if term else [])])
    for a, b in link:
        reach = {j: names.id(("reach", a, j)) for j in range(a, b)}
        cnf.append([kinds[a][0], reach[a]])
        for k in range(4):
            equate(kinds[a][k], kinds[b][k])
        for i, flag in reach.items():
            path = []
            for (j, _), arc in arcs[i].items():
                if j <= b:
                    path.append(arc)
                    if j < b:
                        cnf.append([-flag, -arc, reach[j]])
            cnf.append([-flag, *path])
    for k, (a, b) in enumerate(link):
        for c, d in link[k + 1:]:
            for s in range(3):
                equate(arcs[a].get((c, s)), arcs[b].get((d, s)))
    return names.top, cnf, kinds, arcs


def recover(body, recipe, model, kinds, arcs):
    word = [None] * len(body)
    used = set()
    next_use = {}
    for i, options in enumerate(arcs):
        if kinds[i][0] in model:
            word[i] = 0
        else:
            (j, s), = (key for key, var in options.items() if var in model)
            next_use[i] = j, s
            used.add(j)
    available = [iter([u for u in range(1, 41) if recipe[u] == s]) for s in range(3)]
    for start in sorted(next_use.keys() - used):
        i = start
        code = next(available[next_use[i][1]])
        while i < len(body):
            assert word[i] is None
            word[i] = code
            i, _ = next_use[i]
    chart, forward, reverse = list(range(83)), {}, {}
    for u, emitted in zip(word, body, strict=True):
        h, t, s = 2 * u + 1, 2 * u + 2, recipe[u]
        card = chart[h]
        assert forward.setdefault(card, emitted) == emitted
        assert reverse.setdefault(emitted, card) == card
        chart[s], chart[h], chart[t] = chart[t], chart[s], chart[h]
    forward.update(zip(sorted(set(range(83)) - forward.keys()),
                       sorted(set(range(83)) - reverse.keys()), strict=True))
    return {"word": word, "deck": [forward[i] for i in range(83)]}


def run(tag, body, recipe, budget, known=None):
    total, clauses, kinds, arcs = encode(body, recipe, known)
    path = HERE / ("boolean_" + tag + ".cnf")
    with path.open("x", encoding="ascii", newline="\n") as out:
        out.write(f"p cnf {total} {len(clauses)}\n")
        out.writelines(" ".join(map(str, row)) + " 0\n" for row in clauses)
    name = "eyes-painless-tied-e2-" + tag
    args = ["docker", "run", "--rm", "--name", name, "--cpus=16", "--memory=24g",
            "--mount", f"type=bind,source={path},target=/case.cnf,readonly", IMAGE,
            "-c=16", "-solver=k", "-shr-strat=1", "-gshr-strat=-1", "-v=1", f"-t={budget}", "/case.cnf"]
    log = path.with_suffix(".log")
    start = time.monotonic()
    with log.open("xb") as out:
        try:
            process = subprocess.run(args, stdout=out, stderr=subprocess.STDOUT, timeout=budget + 25)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker", "stop", "--time", "3", name], capture_output=True, timeout=10)
            raise
    wall = time.monotonic() - start
    output = re.sub(r"\x1b\[[0-9;]*m", "", log.read_text(encoding="utf-8"))
    verdict, = re.findall(r"^s (SATISFIABLE|UNSATISFIABLE|UNKNOWN)\s*$", output, re.M)
    assert process.returncode == {"SATISFIABLE": 10, "UNSATISFIABLE": 20, "UNKNOWN": 0}[verdict]
    info = dict(verdict=verdict, seconds=wall, vars=total, clauses=len(clauses), command=args,
                files={f.name: sha(f) for f in (path, log)})
    if verdict == "SATISFIABLE":
        model = {int(u) for line in output.splitlines() if line.startswith("v ")
                 for u in line[2:].split()} - {0}
        assert len(model) == total and {abs(v) for v in model} == set(range(1, total + 1))
        assert all(model.intersection(clause) for clause in clauses)
        panel = recover(body, recipe, model, kinds, arcs)
        replay(panel, recipe, body)
        info["replay"] = check_set({"E2": panel}, recipe, {"E2": body}, [0])
        info["panel"] = panel
    print(tag, verdict, round(wall, 2), len(clauses), flush=True)
    return info


def main():
    data = read(HERE / "result.json")
    source = data["cases"][0]["source"]
    recipe_file = HERE.parent / "three_slot_three_attachments/witness.json"
    recipe = read(recipe_file)["recipe"]
    corpus = ROOT / "data/corpus.json"
    body = read(corpus)["full"]["E2"][3:]
    pinned = run("pinned", source["bodies"]["E2"], recipe, 15, source["words"]["E2"])
    assert "replay" in pinned
    blind = run("blind", source["bodies"]["E2"], recipe, 60)
    result = dict(pinned=pinned, blind=blind)
    if "replay" in blind:
        result["eyes"] = run("eyes", body, recipe, 60)
    files = (corpus, recipe_file, HERE / "BOOLEAN_PLAN.md", HERE / "check.py", Path(__file__))
    result["hashes"] = {p.relative_to(ROOT).as_posix(): sha(p) for p in files}
    result["planted_body_sha256"] = source["sha256"]
    (HERE / "boolean.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
