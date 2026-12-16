import hashlib
import json
import re
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE = HERE.parent/"landing_skip_conditioned_rank"
ASCII = SOURCE/"caph1_10_1.drat"
FORMULA = SOURCE/"caph1_10_1.cnf"
TRIM = HERE.parent/"ordered_unsat_proof/drat-trim.exe"


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle,"sha256").hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def codec(exe,action,source,binary):
    start = time.monotonic()
    output = subprocess.check_output([str(exe),action,str(source),str(binary)],text=True,timeout=240)
    record = re.fullmatch(r"records (\d+) deletions (\d+) literals (\d+)\s*",output)
    assert record
    return dict(counts=list(map(int,record.groups())),seconds=time.monotonic()-start)


def verify(binary):
    path = HERE/"binary.verify.log"
    cmd = [str(TRIM),str(FORMULA),str(binary),"-i","-U","-w","-t","240"]
    begin = time.monotonic()
    guard = False
    with path.open("wb") as handle:
        try:
            result = subprocess.run(cmd,stdout=handle,stderr=subprocess.STDOUT,timeout=260)
        except subprocess.TimeoutExpired:
            guard = True
    raw = path.read_bytes()
    return dict(command=cmd,guard=guard,seconds=time.monotonic()-begin,
                exitcode=None if guard else result.returncode, log_sha256=sha(path),
                verified=not guard and result.returncode==0 and b"s VERIFIED" in raw)


def preflight(exe):
    with tempfile.TemporaryDirectory(dir=HERE) as parent:
        source,binary = (Path(parent)/x for x in ("pre.drat","pre.bin"))
        source.write_bytes(b"1 -127 64 -128 0\nd -127 1 64 -128 0\n0\n")
        assert codec(exe,"encode",source,binary)["counts"]==[3,1,8]
        assert codec(exe,"check",source,binary)["counts"]==[3,1,8]
        damaged = bytearray(binary.read_bytes())
        damaged[1] ^= 1
        binary.write_bytes(damaged)
        assert subprocess.run([str(exe),"check",str(source),str(binary)],
                              capture_output=True,timeout=10).returncode!=0


def main():
    out = HERE/"result.json"
    binary = HERE/"h1_cap10.bin"
    assert not out.exists() and not binary.exists()
    audited = SOURCE/"h1_audit.json"
    serialized = SOURCE/"h1.json"
    evidence = read(audited)
    assert evidence["status"]=="PASS" and evidence["result_sha256"]==sha(serialized)
    original = read(serialized)["outcome"]["verify"]["hashes"]
    assert all(sha(p)==original[p.name] for p in (ASCII,FORMULA))
    compiler = Path(read(HERE.parent/"naugam_origin_dfs/build.json")["compiler"])
    exe = HERE/"codec.exe"
    subprocess.run([str(compiler),"cc","-O3","-o",str(exe),str(HERE/"codec.c")],check=True,timeout=120)
    preflight(exe)
    conversion = codec(exe,"encode",ASCII,binary)
    print("CONVERTED",conversion,binary.stat().st_size,flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        echo = pool.submit(codec,exe,"check",ASCII,binary)
        verified = pool.submit(verify,binary)
        exact = echo.result()
        assert exact["counts"]==conversion["counts"]
        print("SEMANTIC MATCH",exact,flush=True)
        verdict = verified.result()
    refs = [FORMULA,ASCII,audited,serialized,TRIM,HERE/"PLAN.md",Path(__file__).resolve(),
            HERE/"codec.c",exe,binary]
    result = dict(status="VERIFIED_UNSAT" if verdict["verified"] else "UNVERIFIED",
        conversion=conversion,comparison=exact,verifier=verdict,compiler_sha256=sha(compiler),
        binary_size=binary.stat().st_size,hashes={p.relative_to(ROOT).as_posix():sha(p) for p in refs})
    out.write_text(json.dumps(result,indent=2)+"\n",encoding="ascii")
    print(result["status"],round(verdict["seconds"],3),flush=True)


if __name__=="__main__":
    main()
