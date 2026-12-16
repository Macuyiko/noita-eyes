"""Independent coordinate replay and all-key support certificates."""

from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
import subprocess

from run import CORPUS, HERE, P, atlas, sha, tool


def coordinates(n, mode):
    shift = mode%3-1
    for t in range(26,n):
        band,col = divmod(t,26)
        up = (band-1)*26+(col+shift)%26
        if mode>=3 and band%2:
            prior = t+1 if col<25 and t+1<n else None
        else:
            prior = t-1 if col else None
        yield t,up,prior


def replay(block, key, charts, external):
    chart_index,mode,r,s = key
    chart = charts[chart_index]
    ranks = {x:i for i,x in enumerate(chart)}
    coefficient_inverse = pow(r,-1,P)
    decoded = []
    for row in block:
        codes = {}
        for t,u,v in coordinates(len(row),mode):
            if external and u==0:
                continue
            x,y = (chart[row[i]] for i in (t,u))
            z = chart[row[v]] if v is not None else 0
            p = (x-(r*y+s*z))%P
            codes[str(t)] = p
            assert ranks[(r*y+s*z+p)%P] == row[t]
            assert ranks[((x-s*z-p)*coefficient_inverse)%P] == row[u]
        decoded.append(codes)
    return decoded


def lower_check(cases, charts):
    data = [f"{len(charts)} {len(cases)}",*(" ".join(map(str,q)) for q in charts)]
    for rows,external,minimum in cases:
        data.append(str(minimum))
        for mode in range(6):
            triples = [(row[t],row[u],83 if v is None else row[v])
                       for row in rows for t,u,v in coordinates(len(row),mode)
                       if not external or u!=0]
            data.append(str(len(triples)))
            data.extend(" ".join(map(str,x)) for x in triples)
    subprocess.run(tool("g++")+["-O3","-std=c++17","-fopenmp","check.cpp","-o","check"],
                   check=True,timeout=90)
    run = subprocess.run(tool("/out/check"),input="\n".join(data)+"\n",
                         text=True,capture_output=True,check=True,timeout=420)
    lines = [list(map(int,line.split())) for line in run.stdout.splitlines()]
    assert len(lines)==len(cases) and all(failures==0 and steps>0 for failures,steps in lines)
    return [steps for _,steps in lines]


def main():
    receipt = json.loads((HERE/"result.json").read_bytes())
    hashes = receipt["hashes"]
    assert hashes["corpus"]==sha(CORPUS) and hashes["source"]==sha(HERE/"run.py")
    assert hashes["native"]==sha(HERE/"scan.cpp") and hashes["binary"]==sha(HERE/"scan")
    charts,_ = atlas()
    assert sha256(json.dumps(charts).encode()).hexdigest()==hashes["atlas"]
    rows = list(json.loads(CORPUS.read_bytes())["full"].values())
    assert sum(map(len,rows))==1036 and len(charts)*6*82*83==receipt["budget"]
    relabel = receipt["permutation"]
    assert sorted(relabel)==list(range(P))
    matched = [[relabel[x] for x in row] for row in rows]
    batch = []
    for plant in receipt["sources"]:
        case = receipt["cases"][str(plant["seed"])]
        assert case["key"]==plant["key"] and case["width"]==37
        actual = replay(plant["rows"],case["key"],charts,False)
        assert actual==plant["codes"] and plant["recovery"]
        assert sum(map(len,actual[-2:]))==182
        assert len({u for m in actual[:7] for u in m.values()})==37
        batch.append((plant["rows"][:7],False,37))
    keys = {}
    for name,block in (("eyes",rows),("renamed",matched)):
        for external in (0,1):
            tag = name+str(external)
            found = receipt["cases"][tag]
            decoded = replay(block,found["key"],charts,external)
            counts = Counter(u for m in decoded for u in m.values())
            assert len(counts)==found["width"]==80
            assert sum(counts.values())==found["positions"]==802-9*external
            batch.append((block,external,found["width"]))
            keys[tag]=sha256(bytes(found["key"])).hexdigest()
    scans = lower_check(batch,charts)
    out = dict(status="PASS", candidates=len(batch)*receipt["budget"],
               maximum_scan_lengths=scans, key_sha256=keys, result_sha256=sha(HERE/"result.json"),
               audit_sha256=sha(Path(__file__)), native_audit_sha256=sha(HERE/"check.cpp"))
    (HERE/"audit.json").write_text(json.dumps(out,indent=2)+"\n", encoding="utf-8")
    print(json.dumps(out,indent=2))


if __name__ == "__main__":
    main()
