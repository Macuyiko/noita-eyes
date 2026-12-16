import gzip
import hashlib
import itertools
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from pysat.solvers import Solver

from encode import encode


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CORPUS = ROOT / "data/corpus.json"
SOURCE = HERE.parent / "three_slot_tied_recovery/result.json"
CHECKER = HERE.parent / "ordered_unsat_proof/drat-trim.exe"
WINDOW = (38, 73, 30)
BACKBONES = [
    ("star", [0, 0, 0]),
    ("edge_H", [0, 1, 0]), ("edge_T", [0, 2, 0]),
    ("fork_HH", [0, 1, 1]), ("fork_HT", [0, 1, 2]), ("fork_TT", [0, 2, 2]),
    ("path_HH", [0, 1, 3]), ("path_HT", [0, 1, 4]),
    ("path_TH", [0, 2, 3]), ("path_TT", [0, 2, 4]),
]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def physical(deck, word, recipe):
    deck = list(deck)
    result = []
    for u in word:
        h, t, z = 2 * u + 1, 2 * u + 2, recipe[u]
        result.append(deck[h])
        deck[z], deck[t], deck[h] = deck[t], deck[h], deck[z]
    return result


def recover(body, backbone, state, arcs, assignment, window):
    word = [None] * len(body)
    destinations = {}
    targets = set()
    chart = list(backbone)
    for i, options in enumerate(state):
        k, = (k for k, lit in enumerate(options) if lit in assignment)
        if k < 3:
            word[i] = k
            continue
        (j, s), = (pair for pair, lit in arcs[i].items() if lit in assignment)
        assert k == s + 3
        destinations[i] = j, s
        targets.add(j)
    for root in sorted(destinations.keys() - targets):
        new = len(chart)
        chart.append(destinations[root][1])
        while root < len(body):
            assert word[root] is None
            word[root] = new
            root = destinations[root][0]
    assert len(chart) <= 41
    chart += [0] * (41 - len(chart))
    image, inverse = {}, {}
    for u, label in zip(physical(range(83), word, chart), body, strict=True):
        assert image.setdefault(u, label) == label and inverse.setdefault(label, u) == u
    image.update(zip(sorted(set(range(83)) - image.keys()), sorted(set(range(83)) - inverse.keys()), strict=True))
    deck = [image[i] for i in range(83)]
    a, b, n = window
    assert word[a:a + n] == word[b:b + n]
    assert physical(deck, word, chart) == body
    return {"word": word, "recipe": chart, "deck": deck}


def proof_file(tag, variables, clauses, trace):
    dimacs = HERE / (tag + ".cnf")
    proof = HERE / (tag + ".drat")
    log = HERE / (tag + ".verify.log")
    with dimacs.open("x", encoding="ascii", newline="\n") as out:
        out.write(f"p cnf {variables} {len(clauses)}\n")
        out.writelines(" ".join(map(str, c)) + " 0\n" for c in clauses)
    with proof.open("x", encoding="ascii", newline="\n") as out:
        out.write("\n".join(trace + ([] if trace[-1:] == ["0"] else ["0"])) + "\n")
    checked = subprocess.run([str(CHECKER), str(dimacs), str(proof), "-I", "-w", "-t", "65"],
                             capture_output=True, timeout=80)
    log.write_bytes(checked.stdout + checked.stderr)
    assert checked.returncode == 0 and b"s VERIFIED" in checked.stdout
    digests = {}
    for current in (dimacs, proof):
        packed = current.with_suffix(current.suffix + ".gz")
        with current.open("rb") as source, packed.open("xb") as stream:
            with gzip.GzipFile(fileobj=stream, mode="wb", mtime=0, compresslevel=4) as dest:
                digest = hashlib.sha256()
                for chunk in iter(lambda: source.read(65536), b""):
                    digest.update(chunk)
                    dest.write(chunk)
        digests[packed.name] = {"raw": digest.hexdigest(), "gzip": sha(packed)}
        current.unlink()
    return {"archives": digests, "log_sha256": sha(log)}


def solve(tag, body, chart, word=None):
    top, clauses, state, arcs = encode(body, chart, WINDOW, 38, word)
    started = time.monotonic()
    with Solver(name="g4", bootstrap_with=clauses, with_proof=word is None) as s:
        status = None
        while status is None and time.monotonic() - started < 30:
            s.conf_budget(1500)
            status = s.solve_limited()
        row = {"status": "UNKNOWN", "variables": top, "clauses": len(clauses),
               "seconds": time.monotonic() - started, "stats": s.accum_stats()}
        if status is True:
            model = set(s.get_model())
            assert all(model.intersection(c) for c in clauses)
            row["witness"] = recover(body, chart[:3], state, arcs, model, WINDOW)
            row["status"] = "SAT"
        elif status is False:
            assert word is None
            (HERE / (tag + ".phase")).write_text("VERIFY", encoding="ascii")
            trace = s.get_proof() or []
            row.update(proof_file(tag, top, clauses, trace))
            row["status"] = "VERIFIED_UNSAT"
    print(tag, row["status"], round(row["seconds"], 2), flush=True)
    return row


def normalized(items):
    mapping = {}
    return tuple(mapping.setdefault(x, len(mapping)) for x in items)


def tiny():
    patterns = sorted({normalized(i) for i in itertools.product(range(5), repeat=5)})
    count = 0
    for _, chart in BACKBONES:
        positive = {normalized(physical(range(9), w, chart + [s]))
                    for s in range(7) for w in itertools.product(range(4), repeat=5) if w[1] == w[4]}
        for ct in patterns:
            _, cnf, _, _ = encode(ct, chart, (1, 4, 1), 1)
            with Solver(name="g4", bootstrap_with=cnf) as sat:
                assert sat.solve() == (ct in positive), (chart, ct)
            count += 1
    return count


def run_case(tag):
    rows = read(CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036
    plant = read(SOURCE)["cases"][0]["source"]
    word, deck = plant["words"]["E2"], plant["decks"]["E2"]
    chart = dict(BACKBONES)[tag]
    actual_chart = chart + list(itertools.islice(itertools.cycle(range(7)), 38))
    source = physical(deck, word, actual_chart)
    row = {"source": {"deck": deck, "word": word, "recipe": actual_chart, "body": source}}
    row["pinned"] = solve(tag + "_pinned", source, actual_chart, word)
    assert row["pinned"]["status"] == "SAT"
    case = HERE / (tag + ".json")
    case.write_text(json.dumps(row, indent=2) + "\n", encoding="utf-8")
    (HERE / (tag + ".phase")).write_text("TARGET", encoding="ascii")
    row["eyes"] = solve(tag, rows["E2"][3:118], chart)
    case.write_text(json.dumps(row, indent=2) + "\n", encoding="utf-8")


def supervise(tag):
    phase_file = HERE / (tag + ".phase")
    case = HERE / (tag + ".json")
    log = HERE / (tag + ".worker.log")
    with log.open("xb") as stream:
        process = subprocess.Popen([sys.executable, "-B", str(Path(__file__)), tag],
                                   stdout=stream, stderr=subprocess.STDOUT)
        phase = ""
        entered = time.monotonic()
        timeout = False
        try:
            while process.poll() is None:
                seen = phase_file.read_text(encoding="ascii") if phase_file.exists() else ""
                if seen and seen != phase:
                    phase = seen
                    entered = time.monotonic()
                if time.monotonic() - entered > (105 if phase == "VERIFY" else 45):
                    timeout = True
                    process.kill()
                    break
                time.sleep(0.25)
        finally:
            code = process.wait(timeout=10)
    assert case.exists() and (timeout or code == 0), (tag, code, log)
    row = read(case)
    if timeout:
        assert "eyes" not in row
        row["eyes"] = {"status": "UNKNOWN", "reason": "OUTER_WALL", "phase": phase}
    print(tag, row["eyes"]["status"], row["eyes"].get("reason", ""), flush=True)
    row["worker_log_sha256"] = sha(log)
    return row


def main():
    refs = (CORPUS, SOURCE, CHECKER, HERE / "PLAN.md", HERE / "encode.py", Path(__file__))
    receipt = {"hashes": {p.relative_to(ROOT).as_posix(): sha(p) for p in refs},
               "tiny": tiny(), "cases": {}}
    with ThreadPoolExecutor(max_workers=4) as executor:
        tags = [tag for tag, _ in BACKBONES]
        for tag, row in zip(tags, executor.map(supervise, tags), strict=True):
            receipt["cases"][tag] = row
            (HERE / "result.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_case(sys.argv[1])
    else:
        main()
