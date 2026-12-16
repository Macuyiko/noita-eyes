import hashlib
import itertools
import json
import runpy
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(rows, cards, cases, base):
    numeric = lambda row:" ".join(map(str,row))+"\n"
    source = "".join(numeric([len(r),*r]) for r in rows)
    source += numeric([len(cards)])
    source += "".join(numeric(p) for p in cards)
    source += "".join(numeric(p) for p in cases)
    response = subprocess.run(base["cmd"]("/out/pairs"),input=source,text=True,capture_output=True,
                              check=True,timeout=240)
    return [list(map(int,line.split())) for line in response.stdout.splitlines()]


def main():
    raw = (ROOT/"data/corpus.json").read_bytes()
    data = list(json.loads(raw)["full"].values())
    initial = (HERE/"result.json").read_bytes()
    report = json.loads(initial)
    assert report["corpus_sha256"] == sha(raw) and sum(map(len,data)) == 1036
    helper = runpy.run_path(str(HERE/"run.py"))
    subprocess.run(helper["cmd"]("g++")+["-O3","-std=c++17","-fopenmp","paired.cpp","-o","pairs"],
                   check=True,timeout=90)
    marked = [(5,66),(62,66),(13,66),(5,62),(13,62),(77,79)]
    for p in report["plants"]:
        assert run(p["rows"],marked,[p["key"]],helper) == [[2]*len(marked)]
    out = {}
    for tag, rows in (("external37",[r[1:] for r in data]),("ordinary37",data),
                      ("external",[r[1:] for r in data]),("ordinary",data)):
        cases = [r[:3] for r in report["tests"][tag] if r[-1]==3 and r[2]>=5]
        replies = run(rows,marked,cases,helper)
        assert len(replies) == len(cases)
        out[tag] = [[*key,status] for key,status in zip(cases,replies,strict=True)]
        print(tag,len(cases),sum(r[-1] == 2 for r in replies),flush=True)
    receipt = dict(prior_sha256=sha(initial), source_sha256=sha(Path(__file__).read_bytes()),
                  native_sha256=sha((HERE/"paired.cpp").read_bytes()), marked=marked, cases=out)
    (HERE/"paired.json").write_text(json.dumps(receipt,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
