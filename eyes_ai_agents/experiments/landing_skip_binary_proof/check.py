import hashlib
import json
import subprocess
import sys
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"landing_skip_conditioned_rank"


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle,"sha256").hexdigest()


def main():
    original,second = HERE/"result.json",HERE/"windows.json"
    conversion,windows = read(original),read(second)
    for record in (conversion,windows):
        for rel,digest in record["hashes"].items():
            assert sha(ROOT/rel)==digest
    assert conversion["status"]=="UNVERIFIED"
    assert conversion["comparison"]["counts"]==conversion["conversion"]["counts"]
    original_log = HERE/"binary.verify.log"
    assert sha(original_log)==conversion["verifier"]["log_sha256"]
    assert b"read 2786 bytes from proof file" in original_log.read_bytes()
    with (HERE/"h1_cap10.bin").open("rb") as source:
        prefix = source.read(8192)
    assert prefix.index(26)==2784
    stock = HERE.parent/"ordered_unsat_proof/drat-trim.c"
    changed = HERE/"drat-trim-binary.c"
    before,after = b'fopen (argv[2], "r")',b'fopen (argv[2], "rb")'
    contents = stock.read_bytes()
    assert contents.count(before)==2 and changed.read_bytes()==contents.replace(before,after)
    assert "-Dgetc_unlocked=getc" in windows["command"]
    verdict = windows["verdict"]
    log = HERE/"windows.verify.log"
    assert sha(log)==verdict["log_sha256"]
    assert verdict["command"][-5:]==["-i","-U","-w","-t","240"]
    assert Path(verdict["command"][1])==PRIOR/"caph1_10_1.cnf"
    assert Path(verdict["command"][2])==HERE/"h1_cap10.bin"
    checked = subprocess.check_output([sys.executable,"-B",str(PRIOR/"check_h1_proof.py")],
                                      text=True,timeout=30)
    assert "CNF AUDITED" in checked
    branches = read(PRIOR/"audit.json")["target"][0]
    assert [r["status"] for r in branches]==["VERIFIED_UNSAT","UNKNOWN_TIME","VERIFIED_UNSAT","VERIFIED_UNSAT"]
    answer = verdict["status"]
    if answer=="VERIFIED_UNSAT":
        assert b"s VERIFIED" in log.read_bytes() and verdict["exitcode"]==0 and not verdict["guard"]
    result = dict(status="PASS",proof=answer,lower_bound=11 if answer=="VERIFIED_UNSAT" else 10,
                  proof_records=conversion["comparison"]["counts"][0],conversion_sha256=sha(original),
                  windows_sha256=sha(second),checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"audit.json").write_text(json.dumps(result,indent=2)+"\n",encoding="ascii")
    print(result)


if __name__=="__main__":
    main()
