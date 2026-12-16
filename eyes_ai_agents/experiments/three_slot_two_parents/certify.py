import hashlib
import itertools
import json
import subprocess
import time

from pysat.card import CardEnc, EncType
from pysat.formula import IDPool
from pysat.solvers import Solver

from audit import BACKBONES, HERE, normalize, verify
from fit_two import CORPUS, ROOT, read, sha


CHECKER = HERE.parent / "ordered_unsat_proof/drat-trim.exe"
REFLECTION = (0, 2, 1, 4, 3)


def previous_next(sequence):
    groups = {}
    edges = [len(sequence)] * len(sequence)
    for i, symbol in enumerate(sequence):
        if symbol in groups:
            edges[groups[symbol]] = i
        groups[symbol] = i
    return edges


def encode(body, chart, windows, limit, pins=None):
    n = len(body)
    names, lines = IDPool(), []

    def cap(xs, bound=1):
        if len(xs) > bound:
            lines.extend(CardEnc.atmost(xs, bound, vpool=names, encoding=EncType.seqcounter).clauses)

    def exact(xs):
        lines.append(xs)
        cap(xs)

    def same(a, b):
        if a and b:
            lines.extend(([-a, b], [-b, a]))
        elif a or b:
            lines.append([-(a or b)])

    def half(message, attachments, reverse, word):
        def key(*args):
            return names.id((reverse, *args))

        kind = [[key("kind", i, k) for k in range(7)] for i in range(n)]
        times = [[{k: key("time", i, s, k) for k in range(i, n + 1)} for s in range(5)]
                 for i in range(n + 1)]
        arcs = [{} for _ in body]
        incoming = [[[] for _ in range(5)] for _ in body]
        ends = []
        for stage in times:
            for slot in stage:
                exact(list(slot.values()))
        for i, jump in enumerate(previous_next(message)):
            exact(kind[i])
            before, after = times[i:i + 2]
            for u in (0, 1):
                choose = kind[i][u]
                head, tail, z = 2 * u + 1, 2 * u + 2, attachments[u]
                image = list(range(5))
                image[z], image[tail], image[head] = tail, head, z
                lines.extend(([-choose, before[head][i]], [-choose, after[tail][jump]]))
                for site, origin in enumerate(image):
                    if origin != head:
                        lines.extend([-choose, -condition, before[origin][k]]
                                     for k, condition in after[site].items())
            for site in range(5):
                choose = kind[i][site + 2]
                for unaffected in set(range(5)) - {site}:
                    lines.extend([-choose, -flag, before[unaffected][k]] for k, flag in after[unaffected].items())
                choices = []
                for k in range(i + 1, n + 1):
                    if jump < n and k + (1 if site % 2 else 2) > jump:
                        continue
                    edge = arcs[i][k, site] = key("edge", i, k, site)
                    choices.append(edge)
                    lines.extend(([-edge, choose], [-edge, before[site][k]]))
                    if k == n:
                        ends.append(edge)
                    else:
                        incoming[k][site].append(edge)
                        lines.extend(([-edge, kind[k][site + 2]], [-edge, times[k + 1][site][jump]]))
                lines.append([-choose, *choices])
        if limit is not None:
            cap(ends, limit)
        for groups in incoming:
            cap([lit for group in groups for lit in group])
        if word is not None:
            for i, (u, j) in enumerate(zip(word, previous_next(word), strict=True)):
                lines.append([kind[i][u] if u < 2 else arcs[i][j, attachments[u]]])
        return kind, arcs, incoming

    a, x, ix = half(body, chart, False, pins)
    b, y, iy = half(body[::-1], [REFLECTION[s] for s in chart], True, pins[::-1] if pins is not None else None)
    for i in range(n):
        r = n - 1 - i
        for u in (0, 1):
            same(a[i][u], b[r][u])
        for s, v in enumerate(REFLECTION):
            same(a[i][s + 2], b[r][v + 2])
            for j in range(i + 1, n):
                same(x[i].get((j, s)), y[n - 1 - j].get((r, v)))
            for edge, choose, ins in ((x[i].get((n, s)), b[r][v + 2], iy[r][v]),
                                      (y[r].get((n, v)), a[i][s + 2], ix[i][s])):
                lines.append([-choose, *ins, *([edge] if edge else [])])
                if edge:
                    lines.append([-edge, choose])
                    lines.extend([-edge, -e] for e in ins)
    first, second, length = windows
    for k in range(length):
        i, j = first + k, second + k
        for c, d in zip(a[i], a[j], strict=True):
            same(c, d)
        for m in range(k + 1, length):
            for s in range(5):
                same(x[i].get((first + m, s)), x[j].get((second + m, s)))
        reaches = {p: names.id(("reach", i, p)) for p in range(i, j)}
        lines.append([a[i][0], a[i][1], reaches[i]])
        for p, flag in reaches.items():
            filtered = []
            for (dest, _), edge in x[p].items():
                if dest <= j:
                    filtered.append(edge)
                    if dest < j:
                        lines.append([-flag, -edge, reaches[dest]])
            lines.append([-flag, *filtered])
    return names.top, lines


def tiny():
    count = 0
    patterns = sorted({normalize(w) for w in itertools.product(range(5), repeat=5)})
    for a, b in ((0, 3), (1, 4)):
        for chart in BACKBONES.values():
            positive = set()
            for leaf in range(5):
                for word in itertools.product(range(3), repeat=5):
                    if word[a] != word[b]:
                        continue
                    deck, output = list(range(7)), []
                    for u in word:
                        h, t, s = 2 * u + 1, 2 * u + 2, (chart + [leaf])[u]
                        output.append(deck[h])
                        deck[s], deck[t], deck[h] = deck[t], deck[h], deck[s]
                    positive.add(normalize(output))
            for row in patterns:
                _, lines = encode(row, chart, (a, b, 1), 1)
                with Solver(name="g4", bootstrap_with=lines) as s:
                    assert s.solve() == (row in positive)
                count += 1
    return count


def evaluate(case, body, chart, windows, word=None):
    top, lines = encode(body, chart, windows, 39 if word is not None else None, word)
    tick = time.monotonic()
    with Solver(name="g4", bootstrap_with=lines, with_proof=True) as solver:
        answer = None
        while answer is None and time.monotonic() - tick < 75:
            solver.conf_budget(1000)
            answer = solver.solve_limited()
        row = {"vars": top, "clauses": len(lines), "seconds": time.monotonic() - tick,
               "status": "SAT" if answer is True else "UNKNOWN", "stats": solver.accum_stats()}
        if answer is True:
            assignment = set(solver.get_model())
            assert all(assignment.intersection(c) for c in lines)
            print(case, row["status"], round(row["seconds"], 2), flush=True)
            return row
        if answer is None:
            print(case, row["status"], round(row["seconds"], 2), flush=True)
            return row
        trace = solver.get_proof() or []
    dimacs, proof, verify_log = [HERE / (case + s) for s in (".cnf", ".drat", ".verify.log")]
    with dimacs.open("x", newline="\n", encoding="ascii") as out:
        out.write(f"p cnf {top} {len(lines)}\n")
        out.writelines(" ".join(map(str, c)) + " 0\n" for c in lines)
    if not trace or trace[-1].strip() != "0":
        trace.append("0")
    with proof.open("x", newline="\n", encoding="ascii") as out:
        out.write("\n".join(trace) + "\n")
    check = subprocess.run([str(CHECKER), str(dimacs), str(proof), "-I", "-w", "-t", "60"],
                           timeout=75, capture_output=True)
    verify_log.write_bytes(check.stdout + check.stderr)
    assert check.returncode == 0 and b"s VERIFIED" in check.stdout
    row["status"] = "VERIFIED_UNSAT"
    row["files"] = {p.name: sha(p) for p in (dimacs, proof, verify_log)}
    print(case, row["status"], round(row["seconds"], 2), flush=True)
    return row


def main():
    # Pin only completed head-chain evidence while the tail experiment can continue.
    previous = read(HERE / "result.json")["cases"]["head_chain"]
    assert previous["eyes"]["status"] == "INFEASIBLE" and "witness" in previous["blind"]
    local_file = HERE / "local.json"
    pos = read(local_file)["cases"]["head_chain"]["eyes"]["witness"]
    full = read(CORPUS)["full"]
    assert sum(map(len, full.values())) == 1036
    truth = previous["source"]
    verify(truth["deck"], truth["word"], truth["recipe"], truth["body"])
    verify(pos["panel"]["deck"], pos["panel"]["word"], pos["recipe"], full["E2"][39:110])
    planted = evaluate("head_proof_pinned", truth["body"], truth["recipe"], (38, 73, 30), truth["word"])
    local = evaluate("head_proof_local", full["E2"][39:110], pos["recipe"], (15, 50, 2), pos["panel"]["word"])
    assert planted["status"] == local["status"] == "SAT"
    receipt = {"tiny": tiny(), "pinned": planted, "local": local,
               "head_cp_sha256": hashlib.sha256(json.dumps(previous, sort_keys=True).encode()).hexdigest(),
               "hashes": {p.relative_to(ROOT).as_posix(): sha(p) for p in (local_file, CORPUS, CHECKER,
                          HERE / "PROOF_PLAN.md", HERE / "certify.py")}}
    receipt["eyes"] = evaluate("head_proof_full", full["E2"][3:118], [0, 1], (38, 73, 30))
    (HERE / "proof.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
