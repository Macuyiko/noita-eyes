import hashlib
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
TRIM = HERE.parent/"ordered_unsat_proof/drat-trim.exe"


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    source = HERE/"proof_target.cnf"
    dest = HERE/"proof_target_header_fixed.cnf"
    proof = HERE/"proof_target.drat"
    receipt = HERE/"verified_receipt.json"
    log = HERE/"proof_target_header_fixed.log"
    prior = json.loads((HERE/"proof_result.json").read_bytes())
    assert prior["native_status"]=="UNSAT" and prior["proof_status"]=="UNVERIFIED"
    assert prior["proof_sha256"]==sha(proof) and not receipt.exists() and not dest.exists()
    header,body = source.read_bytes().split(b"\n",1)
    p,kind,n,m = header.split()
    assert (p,kind)==(b"p",b"cnf")
    highest = clauses = 0
    for line in body.splitlines():
        if not line or line.startswith(b"c"):
            continue
        tokens = list(map(int,line.split()))
        assert tokens.pop()==0
        clauses += 1
        highest = max(highest,max(map(abs,tokens),default=0))
    assert clauses==int(m) and highest>int(n)
    dest.write_bytes(f"p cnf {highest} {clauses}\r\n".encode()+body)
    assert dest.read_bytes().split(b"\n",1)[1]==body
    try:
        with log.open("w") as handle:
            process = subprocess.run([str(TRIM),str(dest),str(proof)],stdout=handle,stderr=subprocess.STDOUT,timeout=60)
        exitcode = process.returncode
    except subprocess.TimeoutExpired:
        exitcode = None
    verified = exitcode==0 and any(line.strip()=="s VERIFIED" for line in log.read_text().splitlines())
    data = dict(status="VERIFIED_DRAT_UNSAT" if verified else "UNVERIFIED",
                previous_header_count=int(n),corrected_header_count=highest,clauses=clauses,
                unchanged_clause_body_sha256=hashlib.sha256(body).hexdigest(),old_cnf_sha256=sha(source),
                fixed_cnf_sha256=sha(dest),proof_sha256=sha(proof),verifier_sha256=sha(TRIM),
                verifier_log_sha256=sha(log),exitcode=exitcode,checker_sha256=sha(HERE/"verify_receipt.py"))
    receipt.write_text(json.dumps(data,indent=2))
    print(data,flush=True)


if __name__=="__main__":
    main()
