import hashlib
import json
import runpy
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
REL = HERE.parent/"landing_skip_relative_modes"
RANK = HERE.parent/"landing_skip_sparse_modes"
TRANS = HERE.parent/"landing_skip_translation_states"
check_rank = runpy.run_path(str(RANK/"check.py"))["audit_case"]
counter = runpy.run_path(str(HERE.parent/"landing_skip_low_rank/check_clauses.py"))["independent_counter"]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cnf(path):
    header,*lines = path.read_text(encoding="ascii").splitlines()
    raw = [tuple(map(int,c.split())) for c in lines]
    assert all(row[-1]==0 for row in raw)
    assert int(header.split()[-1])==len(raw)
    return int(header.split()[2]),[r[:-1] for r in raw]


def main():
    path = HERE/"split.json"
    result = read(path)
    for rel,digest in result["hashes"].items():
        assert sha(ROOT/rel)==digest
    assert read(REL/"audit.json")["result_sha256"]==sha(REL/"result.json")
    assert read(TRANS/"sat_audit.json")["result_sha256"]==sha(TRANS/"sat.json")
    assert read(HERE/"audit.json")["result_sha256"]==sha(HERE/"result.json")
    prev = read(REL/"result.json")
    assert prev["cases"][0]["verify"]["hashes"]["cap6.cnf"]==sha(REL/"cap6.cnf")
    _,archive = cnf(REL/"cap6.cnf")
    base_end = prev["base_clauses"]
    end = base_end+prev["starting_rank_clauses"]
    base = archive[:base_end]
    bank = set(archive[base_end:end])
    bank.update(tuple(p["clause"]) for case in prev["cases"] for p in case["fresh"])
    bank.update(tuple(p["clause"]) for p in read(TRANS/"sat.json")["fresh"])
    assert len(bank)==result["rank_clauses"] and len(base)==result["base_clauses"]
    corpus = read(ROOT/"data/corpus.json")["full"]
    loc = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    nmap = read(RANK/"result.json")["cases"][-1]["available"]
    ids = {tuple(w):i+1 for i,w in enumerate(nmap)}
    flags = [tuple(ids.get(tuple(corpus[p][j-2:j+1]),0) for p,j in r["cells"]) for r in loc]
    short = read(HERE/"result.json")["cases"][-1]["entries"]
    drift = read(HERE.parent/"landing_skip_isomorph_controls/drift.json")["cases"][-1]["obligations"]
    n,m = len(ids),len(loc)
    checks = []
    for which,a in zip((-1,0,1,2),result["cases"],strict=True):
        assert which==a["translated"] and a["status"]=="VERIFIED_UNSAT"
        additional = []
        for j,(one,two) in enumerate(flags):
            if loc[j]["policy"]==which:
                additional.extend(((-n-2*j-1,),(-n-2*j-2,)))
            elif one and two:
                additional.append(tuple(-v for v in sorted({one,two},reverse=True)))
        for o in drift:
            if o["window"]!=which:
                for edge in o["chains"]:
                    additional.append(tuple(n+2*j+x for j in edge for x in (1,2)))
        aux = n+2*m
        for s in short:
            use = s["cases"][int(s["window"]==which)]
            options = [set(x["on"]) for x in use["accepted"]]
            selector = tuple(range(aux+1,aux+1+len(options)))
            for v,on in zip(selector,options,strict=True):
                additional.extend((-v,(j+1)*(1 if j in on else -1)) for j in s["flags"])
            aux += len(options)
            additional.append(selector)
        assert additional==list(map(tuple,a["extra"])) and aux==a["max_var"]
        new = []
        for record in a["fresh"]:
            selected = record["selected"]
            cert = record["certificate"]
            selected_one = {j+1 for j in selected}
            rebuilt = set()
            for tie,_ in cert["weights"]:
                if tie>=m:
                    rebuilt.add(-(selected[tie-m]+1))
                    continue
                x,y = flags[tie]
                delta = int(x in selected_one)-int(y in selected_one)
                v1,v2 = n+2*tie+1,n+2*tie+2
                rebuilt.update((v1,v2) if delta==0 else (-v1,) if delta==1 else (-v2,))
            assert sorted(rebuilt,key=abs)==record["clause"]
            new.append(dict(chosen=selected,certificate=cert))
        check_rank(corpus,loc,dict(available=nmap,proofs=new,checks=[]),None)
        var,limit = counter(n,7)
        shift = aux-n
        limit = [tuple((v+shift if v>0 else v-shift) if abs(v)>n else v for v in c) for c in limit]
        name = f"cap{which+1}"
        formula,proof = HERE/f"{name}.cnf",HERE/f"{name}.drat"
        variables,actual = cnf(formula)
        assert variables==var+shift
        assert actual==base+additional+sorted(bank)+limit+[tuple(p["clause"]) for p in a["fresh"]]
        for file,digest in a["verify"]["hashes"].items():
            assert sha(HERE/file)==digest
        checker = HERE.parent/"ordered_unsat_proof/drat-trim.exe"
        test = subprocess.run([str(checker),str(formula),str(proof)],capture_output=True,check=True,timeout=45)
        assert b"s VERIFIED" in test.stdout
        checks.append(dict(translated=which,variables=variables,clauses=len(actual),new=len(new),verified=True))
    audit = dict(status="PASS",cases=checks,result_sha256=sha(path),
                 checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"split_audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="ascii")
    print(audit)


if __name__=="__main__":
    main()
