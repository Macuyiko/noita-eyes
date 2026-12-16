"""Compare sampled pair tables with a literal per-head action enumeration."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys

from run import CORPUS,HERE,MODEL,P,ROOT,sha,tool


sys.path.insert(0,str(ROOT))
from experiments.counter_path_sat.run import HEADS,INVERSE,bits,tree


def check(rows,receipt):
    paths=tree(rows)
    summary=receipt["summary"]
    assert len(paths)==summary["nodes"]
    stand=sum(paths[0].domains.get(x,(1<<P)-1).bit_count() for x in range(P))
    assert stand==summary["single_edges"]
    assert sum(mask.bit_count() for mask in receipt["domains"])==summary["arc_edges"]
    lines=[" ".join(map(str,[len(bits(mask)),*bits(mask)])) for mask in HEADS]
    lines.append(str(len(rows)))
    lines.extend(" ".join(map(str,[len(r),*r])) for r in rows)
    for sample in receipt["samples"]:
        flat=[*sample["cards"]]
        for mask in sample["relation"]:
            flat.extend([mask%(1<<64),mask>>64])
        lines.append(" ".join(map(str,flat)))
    native=subprocess.run(tool("/out/check"),input="\n".join(lines)+"\n",text=True,capture_output=True,
                          check=True,timeout=100)
    n,bad,nodes=map(int,native.stdout.split())
    assert n==5 and bad==0 and nodes==summary["nodes"]
    return n


def main():
    data=json.loads((HERE/"result.json").read_bytes())
    files=dict(corpus=CORPUS,source=HERE/"run.py",native=HERE/"scan.cpp",binary=HERE/"scan",model=MODEL)
    assert all(data[f"{k}_sha256"]==sha(path) for k,path in files.items())
    rows=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,rows))==1036
    subprocess.run(tool("g++")+["-O3","-std=c++17","check.cpp","-o","check"],check=True,timeout=90)
    checked={}
    for cut,r in data["scopes"].items():
        checked[cut]=check([row[int(cut):] for row in rows],r)
    plants={}
    for source in data["controls"]:
        receipt=source["report"]
        n=check(source["rows"],receipt)
        index={label:INVERSE[i] for i,label in enumerate(source["root"])}
        assert all(mask>>index[i]&1 for i,mask in enumerate(receipt["domains"]))
        assert all(q["relation"][index[q["cards"][0]]]>>index[q["cards"][1]]&1 for q in receipt["samples"])
        plants[source["seed"]]=dict(tables=n,key_sha256=sha256(bytes(source["root"])).hexdigest())
    out=dict(status="PASS",checked=checked,controls=plants,checker_sha256=sha(HERE/"check.cpp"),
             audit_sha256=sha(Path(__file__)),result_sha256=sha(HERE/"result.json"))
    (HERE/"audit.json").write_text(json.dumps(out,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(out,indent=2))


if __name__=="__main__":
    main()
