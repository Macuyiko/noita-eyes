"""Evaluate interleaved search on the unchanged arbitrary-rule controls."""

from collections import Counter
import json
from pathlib import Path
import subprocess

from run import CAP, CORPUS, HERE, P, decode, sha, tool


def solve(rows, tag):
    lines = [f"{len(rows)} {CAP}"]
    lines.extend(" ".join(map(str,[len(row),*row])) for row in rows)
    output = subprocess.run(tool("/out/interleaved"),input="\n".join(lines)+"\n",
                            text=True,capture_output=True,timeout=150,check=True)
    result = []
    for line in output.stdout.splitlines():
        shard,status,nodes,depth,*key = map(int,line.split())
        entry = dict(shard=shard,status=status,nodes=nodes,depth=depth)
        if status==1:
            assert sorted(key)==list(range(P))
            assert all(decode(row,key) is not None for row in rows)
            entry["key"] = key
        else:
            assert not key
        result.append(entry)
    assert [item["shard"] for item in result]==list(range(16))
    print(tag,dict(Counter(s["status"] for s in result)),max(s["depth"] for s in result),flush=True)
    return result


def main():
    first = HERE/"result.json"
    original = json.loads(first.read_bytes())
    assert original["corpus_sha256"]==sha(CORPUS)
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","interleaved.cpp","-o","interleaved"],
                   capture_output=True,timeout=90,check=True)
    plants = {}
    for p in original["plants"]:
        plants[str(p["seed"])]=solve(p["rows"][:7],p["seed"])
    gate=all(any(s["status"]==1 for s in case) for case in plants.values())
    actual = {}
    if gate:
        rows=list(json.loads(CORPUS.read_bytes())["full"].values())
        for start in (0,1):
            actual[str(start)]=solve([row[start:] for row in rows],f"eyes_{start}")
    record=dict(prior_sha256=sha(first),source_sha256=sha(Path(__file__)),
                native_sha256=sha(HERE/"interleaved.cpp"),binary_sha256=sha(HERE/"interleaved"),
                plants=plants,gate=gate,actual=actual)
    (HERE/"interleaved.json").write_text(json.dumps(record,separators=(",",":")),encoding="utf-8")


if __name__=="__main__":
    main()
