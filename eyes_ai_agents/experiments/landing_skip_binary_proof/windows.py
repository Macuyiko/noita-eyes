import json
import runpy
import subprocess
import tempfile
import time
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
core = runpy.run_path(str(HERE/"run.py"))
FORMULA,ASCII = core["FORMULA"],core["ASCII"]
sha,read = core["sha"],core["read"]
PINNED = HERE.parent/"ordered_unsat_proof/drat-trim.c"


def check(exe,formula,proof,log,budget):
    args = [str(exe),str(formula),str(proof),"-i","-U","-w","-t",str(budget)]
    start = time.monotonic()
    with log.open("wb") as handle:
        try:
            process = subprocess.run(args,stdout=handle,stderr=subprocess.STDOUT,timeout=budget+20)
        except subprocess.TimeoutExpired:
            process = None
    content = log.read_bytes()
    return dict(command=args,wall=time.monotonic()-start,status=(
        "VERIFIED_UNSAT" if process and process.returncode==0 and b"s VERIFIED" in content else
        "TIMEOUT" if process is None or b"s TIMEOUT" in content else "UNVERIFIED"),
        guard=process is None,log_sha256=sha(log),
        exitcode=process.returncode if process else None)


def preflight(exe):
    with tempfile.TemporaryDirectory(dir=HERE) as temp:
        parent = Path(temp)
        formula,proof,log = (parent/x for x in ("case.cnf","proof.bin","verify.log"))
        formula.write_bytes(b"p cnf 13 6\n1 2 0\n1 -2 0\n-1 2 0\n-1 -2 0\n13 1 0\n13 -1 0\n")
        binary = bytes([97,26,0,97,2,0,97,0])
        proof.write_bytes(binary)
        assert check(exe,formula,proof,log,10)["status"]=="VERIFIED_UNSAT"
        proof.write_bytes(binary[:3])
        assert check(exe,formula,proof,log,10)["status"]=="UNVERIFIED"


def main():
    receipt = HERE/"windows.json"
    assert not receipt.exists()
    binary = HERE/"h1_cap10.bin"
    prior = read(HERE/"result.json")
    assert prior["status"]=="UNVERIFIED"
    assert prior["comparison"]["counts"]==prior["conversion"]["counts"]
    for p in (FORMULA,ASCII,binary):
        assert sha(p)==prior["hashes"][p.relative_to(ROOT).as_posix()]
    original = PINNED.read_bytes()
    old,new = b'fopen (argv[2], "r")',b'fopen (argv[2], "rb")'
    assert original.count(old)==2
    updated = original.replace(old,new)
    assert updated.replace(new,old)==original
    changed = HERE/"drat-trim-binary.c"
    changed.write_bytes(updated)
    compiler = Path(read(HERE.parent/"naugam_origin_dfs/build.json")["compiler"])
    program = HERE/"drat-trim-binary.exe"
    cmd = [str(compiler),"cc","-O3","-Dgetc_unlocked=getc","-o",str(program),str(changed)]
    subprocess.run(cmd,check=True,timeout=60)
    preflight(program)
    print("BINARY PREFLIGHT PASS",flush=True)
    answer = check(program,FORMULA,binary,HERE/"windows.verify.log",240)
    files = [FORMULA,ASCII,binary,HERE/"result.json",PINNED,changed,program,
             HERE/"WINDOWS_PLAN.md",Path(__file__).resolve()]
    info = dict(verdict=answer,command=cmd,compiler_sha256=sha(compiler),hashes={
        p.relative_to(ROOT).as_posix():sha(p) for p in files})
    receipt.write_text(json.dumps(info,indent=2)+"\n",encoding="ascii")
    print(answer["status"],round(answer["wall"],3),flush=True)


if __name__=="__main__":
    main()
