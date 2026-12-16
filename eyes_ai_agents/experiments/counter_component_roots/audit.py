"""Independently replay every structured root in physical deck coordinates."""

from hashlib import sha256
import json
from pathlib import Path
import subprocess

from run import CORPUS,HERE,P,PRIOR,atlas,sha,tool


def audit_plant(plant,charts):
    rank=charts[plant["chart"]]
    key=plant["key"]
    n=key[-1]
    original=[rank.index((i-plant["cut"])%P) for i in range(P)]
    total=0
    for identifier,phases in plant["fit"]["full"]:
        chart,cut=divmod(identifier,P)
        root=[charts[chart].index((i-cut)%P) for i in range(P)]
        flip=0 if root==original else 1
        if flip:
            assert root==[original[(n-1-i)%P] for i in range(P)]
        for p,(row,moves,start) in enumerate(zip(plant["rows"],plant["inputs"],plant["phases"],strict=True)):
            if p<7:
                assert (phases>>(2*p))&(1<<(start^flip))
            deck=root[:]
            for t,(eye,h) in enumerate(zip(row[plant["offset"]:],moves,strict=True)):
                if flip:
                    h=n-1-h
                a,b,_=key
                if (t+start+flip)%2:
                    a,b=-a,-b
                assert deck[h]==eye
                passive=(h+a)%P
                deck[passive],deck[h]=deck[h],deck[passive]
                deck=[deck[(i-b)%P] for i in range(P)]
            if p>=7 and flip==0:
                total+=len(moves)
    return dict(reserve=total,key_sha256=sha256(json.dumps([original,key,plant["phases"]]).encode()).hexdigest())


def main():
    result=json.loads((HERE/"result.json").read_bytes())
    raw=list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,raw))==1036
    files=dict(corpus=CORPUS,prior=PRIOR,source=HERE/"run.py",native=HERE/"replay.cpp",binary=HERE/"replay")
    assert all(result[f"{k}_sha256"]==sha(path) for k,path in files.items())
    shapes=json.loads(PRIOR.read_bytes())
    charts=atlas()
    assert len(charts)==result["chart_count"]==len(set(charts))
    assert result["charts_sha256"]==sha256(json.dumps(charts).encode()).hexdigest()
    assert all(q[0]==0 and sorted(q)==list(range(P)) for q in charts)
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","check.cpp","-o","check"],check=True,timeout=90)
    cert={}
    for s,record in result["results"].items():
        first=int(s)
        prior=shapes["results"][s]
        expected=[k[:3] for k,score in zip(prior["keys"],prior["hits"]) if score[4] or score[5]>=0]
        assert record["keys"]==expected
        assert record["candidates"]==len(expected)*len(charts)*P
        lines=[str(len(charts)),*(" ".join(map(str,q)) for q in charts),"9"]
        lines.extend(" ".join(map(str,[len(r)-first,*r[first:]])) for r in raw)
        lines.extend(" ".join(map(str,k)) for k in expected)
        run=subprocess.run(tool("/out/check"),input="\n".join(lines)+"\n",text=True,capture_output=True,
                           check=True,timeout=240)
        checks=[tuple(map(int,row.split())) for row in run.stdout.splitlines()]
        assert checks==[(r["opening"],0) for r in record["results"]]
        assert not record["nonempty"] and sum(a for a,_ in checks)==record["opening"]
        cert[s]=record["candidates"]
    controls={p["seed"]:audit_plant(p,charts) for p in result["controls"]}
    assert [p["reserve"] for p in controls.values()]==[234,232]
    verification=dict(status="PASS",exhaustive_physical_checks=cert,controls=controls,
                      result_sha256=sha(HERE/"result.json"),checker_sha256=sha(HERE/"check.cpp"),
                      audit_sha256=sha(Path(__file__)))
    (HERE/"audit.json").write_text(json.dumps(verification,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(verification,indent=2))


if __name__=="__main__":
    main()
