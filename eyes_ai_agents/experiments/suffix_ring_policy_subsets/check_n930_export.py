import hashlib
import json
import runpy
from pathlib import Path

import z3

HERE = Path(__file__).resolve().parent
PROOF = HERE.parent/"suffix_ring_centered_solver"
BASIS = HERE.parent/"suffix_ring_short_sums"
SOURCES = HERE.parent/"suffix_ring_jump/sources.json"


def read(path):
    return json.loads(path.read_bytes())


def shape(text):
    sizes = {}
    for line in text.splitlines():
        if not line or line[0] in "pc":
            continue
        n = len(line.split()) - 1
        sizes[n] = sizes.get(n,0) + 1
    return sizes


def main():
    original = runpy.run_path(str(PROOF/"proof.py"))
    chain = read(BASIS/"chain.json")["outcomes"]
    cases = read(BASIS/"result.json")["results"]
    sources = read(SOURCES)
    checks = []
    then = z3.Then

    def checked_then(*args):
        tactic = then(*args)
        def apply(goal):
            results = tactic(goal)
            assert len(results)==1
            count = 0
            for clause in results[0]:
                for literal in clause.children() if z3.is_or(clause) else [clause]:
                    atom = literal.arg(0) if z3.is_not(literal) else literal
                    assert z3.is_bool(atom) and z3.is_const(atom)
                    count += 1
            checks.append(count)
            return results
        return apply

    z3.Then = checked_then
    profiles = []
    for i in range(3):
        key = sources[i]["ring"] if i < 2 else None
        fresh = original["cnf"](cases[i]["equations"],chain[i][-1]["restricted"],key,i==2)
        file = PROOF/(f"proof_control{i}.cnf" if i<2 else "proof_target.cnf")
        profiles.append(dict(saved=shape(file.read_text()),regenerated=shape(fresh)))
    result = dict(status="PASS",regenerated_literals=checks,clause_length_profiles=profiles,
                  scope="pure-literal regeneration; not clause-sequence or variable-bijection equivalence",
                  original_proof_sha256=hashlib.sha256((PROOF/"proof_target.drat").read_bytes()).hexdigest())
    (HERE/"n930_export_audit.json").write_text(json.dumps(result,indent=2))
    print(result)


if __name__=="__main__":
    main()
