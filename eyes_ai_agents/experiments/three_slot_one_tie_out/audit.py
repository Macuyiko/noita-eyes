import itertools
import json
import subprocess

from pysat.solvers import Solver

from run import CHECKER, HERE, ROOT, encode, physical, read, sha


def signature(word):
    labels = {}
    return tuple(labels.setdefault(a, len(labels)) for a in word)


def tiny():
    count = 0
    patterns = sorted({signature(w) for w in itertools.product(range(6), repeat=6)})
    for recipe in ([0, 0, 1, 2], [0, 1, 1, 2]):
        for runs in ([(0, 3, 1), (2, 5, 1)], [(0, 3, 2)]):
            # Compare to literal equalities without using the SAT next-use representation.
            valid = {signature(physical(w, recipe, list(range(9))))
                     for w in itertools.product(range(4), repeat=6)
                     if all(w[a:a + n] == w[b:b + n] for a, b, n in runs)}
            for body in patterns:
                _, cnf, _, _ = encode(body, recipe, None, runs)
                with Solver(name="g4", bootstrap_with=cnf) as s:
                    assert s.solve() == (body in valid), (recipe, runs, body)
                count += 1
    return count


if __name__ == "__main__":
    path = HERE / "result.json"
    outcome = read(path)
    for f, digest in outcome["hashes"].items():
        assert sha(ROOT / f) == digest
    with_cases = {"status": "PASS", "tiny": tiny(), "result_sha256": sha(path), "proofs": {}}
    for tag, ra in (("13", [54, 89]), ("14", [55, 90])):
        row = outcome["cases"][tag]
        assert row["tie_removed_raw"] == ra and row["open"]["status"] == "VERIFIED_UNSAT"
        for f, digest in row["open"]["files"].items():
            assert sha(HERE / f) == digest
        cnf, trace = [HERE / (tag + "_open" + ext) for ext in (".cnf", ".drat")]
        proc = subprocess.run([str(CHECKER), str(cnf), str(trace), "-I", "-w", "-t", "80"],
                              capture_output=True, timeout=95)
        assert proc.returncode == 0 and b"s VERIFIED" in proc.stdout
        log = HERE / (tag + "_proof.recheck.log")
        log.write_bytes(proc.stdout + proc.stderr)
        with_cases["proofs"][tag] = sha(log)
    (HERE / "audit.json").write_text(json.dumps(with_cases, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(with_cases, indent=2))
