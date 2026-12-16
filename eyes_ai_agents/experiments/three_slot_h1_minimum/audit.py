import hashlib
import json
import subprocess

from pysat.solvers import Solver

from run import CHECKER, CORPUS, HERE, ROOT, WITNESS, encode, inputs, read, sha


def own_replay(record, recipe):
    state = record["deck"][:]
    assert sorted(state) == list(range(83))
    labels = []
    for u in record["word"]:
        h, t, z = 2 * u + 1, 2 * u + 2, recipe[u]
        labels.append(state[h])
        perm = list(range(83))
        perm[h], perm[t], perm[z] = z, h, t
        state = [state[j] for j in perm]
    return labels


def check_fixed_word(body, recipe, word, limit, expected):
    top, clauses, _, _, selectors = encode(body, recipe, word, limit)
    with Solver(name="g4", bootstrap_with=clauses) as solver:
        answer = solver.solve()
        assert answer == expected
        if answer:
            model = set(solver.get_model())
            assert all(model.intersection(c) for c in clauses)
            return [k for k, flag in enumerate(selectors) if flag in model]
    return None


if __name__ == "__main__":
    src = HERE / "result.json"
    data = read(src)
    for f, digest in data["hashes"].items():
        assert sha(ROOT / f) == digest
    assert data["control"]["status"] == "SAT"
    ctl_body, recipe, _, _ = inputs("control")
    assert own_replay(data["control"]["panel"], recipe) == ctl_body
    actual = read(CORPUS)["full"]["E2"][3:118]
    known = read(WITNESS)["panels"]["E2"]
    assert own_replay(known, recipe) == actual
    word = known["word"]
    violations = [i for i in range(30) if word[38 + i] != word[73 + i]]
    assert violations and check_fixed_word(actual, recipe, word, len(violations), True) == violations
    assert check_fixed_word(actual, recipe, word, len(violations) - 1, False) is None
    report = {"status": "PASS", "result_sha256": sha(src),
              "archived_actual_word_mismatches": violations, "proofs": {}}
    for budget in (2, 3, 4):
        tag = f"{budget}_open"
        row = data["cases"][str(budget)]["open"]
        assert row["status"] == "VERIFIED_UNSAT"
        for f, digest in row["files"].items():
            assert sha(HERE / f) == digest
        top, clauses, _, _, _ = encode(*inputs(tag))
        cnf, proof, log = [HERE / (tag + x) for x in (".cnf", ".drat", ".recheck.log")]
        digest = hashlib.sha256(f"p cnf {top} {len(clauses)}\n".encode("ascii"))
        for c in clauses:
            digest.update((" ".join(map(str, c)) + " 0\n").encode("ascii"))
        assert digest.hexdigest() == sha(cnf)
        run = subprocess.run([str(CHECKER), str(cnf), str(proof), "-I", "-w", "-t", "120"],
                             capture_output=True, timeout=145)
        assert run.returncode == 0 and b"s VERIFIED" in run.stdout
        log.write_bytes(run.stdout + run.stderr)
        report["proofs"][str(budget)] = sha(log)
    (HERE / "audit.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
