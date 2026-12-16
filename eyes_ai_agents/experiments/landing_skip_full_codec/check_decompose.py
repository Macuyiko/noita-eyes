import json
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
audit = runpy.run_path(str(HERE/"check.py"))
read,sha,decode,anchored = (audit[k] for k in ("read","sha","decode","anchored"))


def main():
    path = HERE/"decompose.json"
    result = read(path)
    modes = read(HERE/"modes.json")
    for record in (result,modes):
        for rel,digest in record["hashes"].items():
            assert sha((ROOT/rel).read_bytes())==digest
    sources = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    cases = []
    for source,case,space in zip(sources,result["cases"],modes["cases"],strict=True):
        assert case["status"]=="RECOVERED"
        rows = source["rows"]
        ring,book,_ = anchored(source)
        assert ring==case["ring"] and book==case["book"]
        inputs,m = decode(rows,ties,ring,book)
        assert sha(bytes(inputs.values()))==case["inputs_sha256"]
        assert len(set(inputs.values()))==case["used"]==42
        assert case["book_matches"] and case["key_matches"]==83
        eligible = read(HERE.parent/"landing_skip_sparse_modes/result.json")["cases"][len(cases)]["available"]
        assert case["known_modes_sha256"]==sha(bytes(m[tuple(w)] for w in eligible))
        active = set(range(83))-set(space["inactive"])
        count = 0
        for p,row in rows.items():
            for j in range(3,len(row)):
                x,y,z = (ring.index(a) for a in row[j-2:j+1])
                u = inputs[p,j]
                move = (x+u)%83
                if move==y:
                    move = (move+u)%83
                assert move==z
                count += all(a in active for a in row[j-2:j+1])
        assert count==case["active_only_cells"]
        assert len(active)==case["active"]==space["active"]
        assert case["free"]==space["free_active"]
        assert all(ring[r]==int(a) for a,r in space["fixed"].items())
        cases.append(dict(active=len(active),fixed=len(space["fixed"]),remaining=83-len(active),
                          active_only_cells=count,key_matches=83,verified_inputs=len(inputs)))
    report = dict(status="PASS",result_sha256=sha(path.read_bytes()),modes_sha256=sha((HERE/"modes.json").read_bytes()),
                 checker_sha256=sha(Path(__file__).read_bytes()),cases=cases)
    (HERE/"decompose_audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="ascii")
    print(report)


if __name__=="__main__":
    main()
