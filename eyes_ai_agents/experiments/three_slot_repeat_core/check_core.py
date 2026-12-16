import hashlib
import json
import subprocess
from collections import Counter

from core import CHECKER, CORPUS, HERE, ROOT, boolean, read, sha, solve


def main():
    source = HERE / "result.json"
    raw = read(CORPUS)["full"]["E2"]
    result = read(source)
    for name, digest in result["hashes"].items():
        assert sha(ROOT / name) == digest
    assert result["pinned"]["replay"]["ties"] == 30 and result["untied"]["status"] == "SAT"
    assert all(t["status"] == "SAT" for t in result["one_cell_trims"])
    assert len(result["one_cell_trims"]) == 2
    assert [t["ties"] for t in result["trials"][:30]] == [[i, 1] for i in range(30)]
    assert [t["ties"] for t in result["trials"][30:]] == [[i, 2] for i in range(14)]
    receipt = {"status": "PASS", "result_sha256": sha(source), "verified_proofs": {},
               "discovery": {n: dict(Counter(t["status"] for t in result["trials"] if t["ties"][1] == n))
                             for n in (1, 2)}}
    for tag in ("full", "local"):
        item = result[tag + "_proof"]
        for name, digest in item["files"].items():
            assert sha(HERE / name) == digest
        a, b = item["region"]
        offset, length = item["ties"]
        assert a <= 41 + offset and b >= 76 + offset + length
        boolean.WINDOWS = ((("E2", 44 + offset - a), ("E2", 79 + offset - a), length),)
        recipe = [0] + [s for s in range(3) for _ in range(b - a)]
        top, clauses, _, _ = boolean.encode(raw[a:b], recipe, None)
        check = hashlib.sha256(f"p cnf {top} {len(clauses)}\n".encode("ascii"))
        for clause in clauses:
            check.update((" ".join(map(str, clause)) + " 0\n").encode("ascii"))
        cnf = HERE / (tag + ".cnf")
        assert check.hexdigest() == sha(cnf)
        args = [str(CHECKER), str(cnf), str(HERE / (tag + ".drat")), "-I", "-w", "-t", "60"]
        core = HERE / "local_clause_core.cnf"
        if tag == "local":
            args += ["-c", str(core)]
        proc = subprocess.run(args, capture_output=True, timeout=75)
        assert proc.returncode == 0 and b"s VERIFIED" in proc.stdout
        log = HERE / (tag + ".recheck.log")
        log.write_bytes(proc.stdout + proc.stderr)
        receipt["verified_proofs"][tag] = {"region": item["region"], "ties": item["ties"],
                                           "recheck_sha256": sha(log)}
        if tag == "local":
            with core.open(encoding="ascii") as stream:
                header = next(stream).split()
                assert header[:2] == ["p", "cnf"]
                assert int(header[-1]) == sum(1 for line in stream if line.strip())
            receipt["local_core"] = {"clauses": int(header[-1]), "sha256": sha(core)}
    local = result["local_proof"]
    region = tuple(local["region"])
    offset, length = local["ties"]
    assert length == 2
    receipt["local_singletons"] = [solve(f"only_{k}", raw, region, (k, 1), proof=True)
                                   for k in (offset, offset + 1)]
    receipt["audit_plan_sha256"] = sha(HERE / "AUDIT_PLAN.md")
    (HERE / "audit.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))


if __name__ == "__main__":
    main()
