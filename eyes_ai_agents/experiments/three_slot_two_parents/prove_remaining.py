import json

from certify import CHECKER, CORPUS, HERE, ROOT, evaluate, read, sha, tiny, verify


if __name__ == "__main__":
    full_file, local_file, head_file = (HERE / name for name in ("result.json", "local.json", "proof.json"))
    full, local = read(full_file)["cases"], read(local_file)["cases"]
    rows = read(CORPUS)["full"]
    assert sum(map(len, rows.values())) == 1036 and read(head_file)["eyes"]["status"] == "VERIFIED_UNSAT"
    refs = (full_file, local_file, head_file, CORPUS, CHECKER, HERE / "certify.py",
            HERE / "prove_remaining.py", HERE / "REMAINING_PROOF_PLAN.md")
    out = {"tiny": tiny(), "hashes": {p.relative_to(ROOT).as_posix(): sha(p) for p in refs}, "cases": {}}
    for tag, z in (("siblings", 0), ("tail_chain", 2)):
        truth = full[tag]["source"]
        fitted = local[tag]["eyes"]["witness"]
        panel = fitted["panel"]
        expected = rows["E2"][39:110]
        verify(truth["deck"], truth["word"], truth["recipe"], truth["body"])
        verify(panel["deck"], panel["word"], fitted["recipe"], expected)
        pinned = evaluate(tag + "_proof_pinned", truth["body"], truth["recipe"], (38, 73, 30), truth["word"])
        local_positive = evaluate(tag + "_proof_local", expected, fitted["recipe"], (15, 50, 2), panel["word"])
        assert pinned["status"] == local_positive["status"] == "SAT"
        out["cases"][tag] = {"pinned": pinned, "local": local_positive,
                             "eyes": evaluate(tag + "_proof_full", rows["E2"][3:118], [0, z], (38, 73, 30))}
        (HERE / "remaining_proofs.json").write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8")
