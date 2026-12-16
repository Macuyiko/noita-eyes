import hashlib
import json
import re
from collections import defaultdict
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(data):
    return hashlib.sha256(data).hexdigest()


def decode(rows, ties, ring, book):
    assert len(ring)==83 and sorted(ring)==list(range(83))
    assert 0 in book and not any(u and 2*u%83 in book for u in book)
    index = [ring.index(c) for c in range(83)]
    outputs,modes = {},{}
    for p,row in rows.items():
        for i in range(3,len(row)):
            tri = tuple(row[i-2:i+1])
            a,b,c = [index[x] for x in tri]
            normal,mid = (c-a)%83,(c-b)%83
            midpoint = (b-mid)%83==a and mid in book
            assert (normal in book) != midpoint
            u = mid if midpoint else normal
            outputs[p,i] = u
            modes[tri] = midpoint
    assert len(outputs)==1009
    assert all(outputs[tuple(e["cells"][0])]==outputs[tuple(e["cells"][1])] for e in ties)
    return outputs,modes


def anchored(source):
    seed = source["ring"]
    start = seed.index(17)
    delta = (seed.index(36)-start)%83
    ring = [seed[(start+i*delta)%83] for i in range(83)]
    inverse = pow(delta,-1,83)
    book = sorted(inverse*u%83 for u in source["codes"])
    assert ring[:2]==[17,36]
    return ring,book,inverse


def main():
    path = HERE/"result.json"
    result = read(path)
    for rel,digest in result["hashes"].items():
        assert sha((ROOT/rel).read_bytes())==digest
    target = read(ROOT/"data/corpus.json")["full"]
    sources = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    cases = [s["rows"] for s in sources]+[target]
    known = []
    for i,(rows,built) in enumerate(zip(cases,result["preflight"],strict=True)):
        assert sum(map(len,rows.values()))==1036
        groups = defaultdict(set)
        for r in rows.values():
            for a,b,c in zip(r[1:],r[2:],r[3:]):
                if a!=c:
                    groups[a,c].add(b)
        assert built["directions"]==len(groups)
        assert built["chords"]==len({frozenset(p) for p in groups})
        assert built["total_modes"]==sum(len(g)==1 for g in groups.values())
        eligible = set()
        for e in ties:
            for p,t in e["cells"]:
                a,b,c = rows[p][t-2:t+1]
                if a!=c and len(groups[a,c])==1:
                    eligible.add((a,b,c))
        assert len(eligible)==built["tied_modes"]
        if i<2:
            s = sources[i]
            ring,book,inverse = anchored(s)
            observed,_ = decode(rows,ties,ring,book)
            original,_ = decode(rows,ties,s["ring"],s["codes"])
            assert observed=={k:inverse*v%83 for k,v in original.items()}
            assert built["pinned"]=="OPTIMAL" and sha(bytes(ring))==built["normalized_key_sha256"]
            assert sha(bytes(book))==built["normalized_book_sha256"]
            known.append((ring,book))
    outcomes = result["outcomes"]
    assert [r["label"] for r in outcomes[:3]]==["control0","control1","eyes"]
    eligible = all("ring" in r for r in outcomes[:2])
    assert eligible==(outcomes[2]["status"]!="NOT_RUN_CONTROL_GATE")
    assert len(outcomes)==(3 if eligible else 5)
    checked = []
    for rec in outcomes:
        label,status = rec["label"],rec["status"]
        log = HERE/f"{label}.log"
        if status=="NOT_RUN_CONTROL_GATE":
            assert not log.exists()
            checked.append(dict(label=label,status=status))
            continue
        raw = log.read_bytes()
        assert sha(raw)==rec["log_sha256"]
        text = raw.decode("ascii")
        assert "num_search_workers: 16" in text and "random_seed: 953" in text
        i = 2 if label=="eyes" else int(label[-1])
        limit = 60 if i==2 else 25 if label.startswith("oracle") else 45
        assert re.search(rf"max_time_in_seconds: {limit}\b",text)
        for key in ("status","branches","conflicts"):
            assert re.findall(rf"(?m)^{key}: (\w+)",text)==[str(rec[key])]
        phases = re.findall(r"Starting search at ([0-9.]+)s",text)
        assert len(phases)<=1
        if label.startswith("oracle"):
            assert rec["supplied"]==result["preflight"][i]["tied_modes"]
        else:
            assert rec["supplied"]==0 and rec["model_sha256"]==result["preflight"][i]["model_sha256"]
        r = dict(label=label,status=status,start=float(phases[0]) if phases else None,wall=rec["wall"],
                branches=rec["branches"],conflicts=rec["conflicts"],supplied=rec["supplied"])
        if "ring" in rec:
            outputs,modes = decode(cases[i],ties,rec["ring"],rec["book"])
            assert sha(bytes(rec["ring"]))==rec["key_sha256"]
            assert sha(bytes(outputs.values()))==rec["inputs_sha256"]
            r["used"] = len(set(outputs.values()))
            assert r["used"]==rec["used"]
            if i<2:
                original,old_modes = decode(cases[i],ties,*known[i])
                if label.startswith("oracle"):
                    for e in ties:
                        for p,t in e["cells"]:
                            w = tuple(cases[i][p][t-2:t+1])
                            assert old_modes[w]==modes[w]
                r["normalized_key_agreement"] = sum(a==b for a,b in zip(rec["ring"],known[i][0],strict=True))
                r["original_input_agreement"] = sum(outputs[k]==v for k,v in original.items())
        checked.append(r)
    audit = dict(status="PASS",outcomes=checked,result_sha256=sha(path.read_bytes()),
                 checker_sha256=sha(Path(__file__).resolve().read_bytes()))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="ascii")
    print(audit)


if __name__=="__main__":
    main()
