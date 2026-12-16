import hashlib
import itertools
import json
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
CHORD = HERE.parent/"landing_skip_chord_logs"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def independent_counter(n,k):
    aux = {}
    def threshold(i,j):
        # At least j of the first i modes are selected.
        return aux.setdefault((i,j),n+1+len(aux))
    clauses = []
    for i in range(1,n-k+1):
        clauses.append((-i,threshold(i,1)))
        for j in range(1,k+1):
            current = threshold(i+j-1,j)
            if i<n-k:
                clauses.append((-current,threshold(i+j,j)))
            if j<k:
                clauses.append((-(i+j),-current,threshold(i+j,j+1)))
            else:
                clauses.append((-(i+j),-current))
    return n+len(aux),clauses


def main():
    path = HERE/"clauses.json"
    experiment = read(path)
    for rel,digest in experiment["hashes"].items():
        assert sha(ROOT/rel)==digest
    audit = read(HERE/"audit.json")
    assert audit["status"]=="PASS" and audit["result_sha256"]==sha(HERE/"result.json")
    corpus = read(ROOT/"data/corpus.json")["full"]
    assert sum(map(len,corpus.values()))==1036
    tie_data = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    pairs = [tuple(tuple(corpus[panel][i-2:i+1]) for panel,i in e["cells"]) for e in tie_data]
    modes_file = HERE.parent/"landing_skip_sparse_modes/result.json"
    words = [tuple(w) for w in read(modes_file)["cases"][-1]["available"]]
    mode_id = {w:i for i,w in enumerate(words)}
    local = [set(mode_id[w] for w in pair if w in mode_id) for pair in pairs]
    states = read(HERE/"result.json")["cases"][-1]["proofs"]
    library = set()

    def nogood(selected,certificate):
        picked = set(selected)
        variables = set()
        for row,coefficient in certificate["weights"]:
            assert coefficient
            if row<len(pairs):
                variables |= local[row]
            else:
                variables.add(selected[row-len(pairs)])
        return tuple(-(v+1) if v in picked else v+1 for v in sorted(variables))

    for p in states:
        cert = p["rule"].get("rank")
        if cert:
            library.add(nogood(p["selected"],cert))
    assert not experiment["fresh"]
    logs = read(CHORD/"result.json")["cases"][-1]["candidates"]
    table_file = read(CHORD/"audit.json")
    assert table_file["status"]=="PASS"
    table_count = []
    for c in table_file["cases"][-1]["tables"]:
        ids = sorted(mode_id[tuple(logs[i])] for i in c["flags"])
        allowed = {frozenset(mode_id[tuple(logs[i])] for i in v) for v in c["masks"]}
        for k in range(len(ids)+1):
            for on in itertools.combinations(ids,k):
                if frozenset(on) not in allowed:
                    table_count.append(tuple(-(i+1) if i in on else i+1 for i in ids))
    cnf = HERE/"cap5.cnf"
    header,*rows = cnf.read_text(encoding="ascii").splitlines()
    parsed = [tuple(map(int,row.split())) for row in rows]
    assert all(c[-1]==0 for c in parsed)
    clauses = [c[:-1] for c in parsed]
    variables,counter = independent_counter(len(words),5)
    assert header==f"p cnf {variables} {len(clauses)}" and variables==experiment["variables"]
    assert clauses[:len(counter)]==counter and len(counter)==experiment["cardinality_clauses"]
    end_table = len(counter)+len(table_count)
    assert sorted(clauses[len(counter):end_table])==sorted(table_count)
    assert clauses[end_table:] == sorted(library)
    proof = HERE/"cap5.drat"
    assert sha(proof)==experiment["verify"]["proof_sha256"]
    assert sha(HERE/"cap5.verify.log")==experiment["verify"]["log_sha256"]
    trim = HERE.parent/"ordered_unsat_proof/drat-trim.exe"
    output = subprocess.run([str(trim),str(cnf),str(proof)],timeout=60,capture_output=True,check=True)
    assert b"s VERIFIED" in output.stdout
    receipt = dict(status="PASS",clauses=len(clauses),rank_clauses=len(library),
                   table_clauses=len(table_count),counter_clauses=len(counter),
                   proof_sha256=sha(proof),cnf_sha256=sha(cnf),result_sha256=sha(path))
    (HERE/"clauses_audit.json").write_text(json.dumps(receipt,indent=2)+"\n",encoding="ascii")
    print(receipt)


if __name__=="__main__":
    main()
