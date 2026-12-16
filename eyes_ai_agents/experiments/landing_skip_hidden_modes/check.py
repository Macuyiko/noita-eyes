import hashlib
import itertools
import json
import runpy
import subprocess
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RANK = HERE.parent/"landing_skip_sparse_modes"
LOW = HERE.parent/"landing_skip_low_rank"
LOG = HERE.parent/"landing_skip_chord_logs"
REL = HERE.parent/"landing_skip_relative_modes"
TRANS = HERE.parent/"landing_skip_translation_states"
SHORT = HERE.parent/"landing_skip_short_returns"
verify_rank = runpy.run_path(str(RANK/"check.py"))["audit_case"]
counter = runpy.run_path(str(LOW/"check_clauses.py"))["independent_counter"]
physical = runpy.run_path(str(HERE.parent/"landing_skip_full_codec/check.py"))


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def context(rows,ties,index):
    flags = read(RANK/"result.json")["cases"][index]["available"]
    ids = {tuple(w):i+1 for i,w in enumerate(flags)}
    pairs = [tuple(ids.get(tuple(rows[p][t-2:t+1]),0) for p,t in e["cells"]) for e in ties]
    n,m = len(flags),len(pairs)
    relative = [(n+2*j+1,n+2*j+2) for j in range(m)]
    base = []
    for (a,b),(pos,neg) in zip(pairs,relative,strict=True):
        variables = sorted({a,b}-{0})
        for mask in itertools.product((False,True),repeat=len(variables)):
            chosen = {v for v,used in zip(variables,mask,strict=True) if used}
            block = tuple(-v if v in chosen else v for v in variables)
            d = int(a in chosen)-int(b in chosen)
            base.extend((block+(pos if d==1 else -pos,),block+(neg if d==-1 else -neg,)))
    words = read(LOG/"result.json")["cases"][index]["candidates"]
    local = read(LOG/"audit.json")["cases"][index]["tables"]
    for tab in local:
        use = sorted(ids[tuple(words[i])] for i in tab["flags"])
        masks = {frozenset(ids[tuple(words[i])] for i in v) for v in tab["masks"]}
        for bits in itertools.product((False,True),repeat=len(use)):
            on = frozenset(v for v,b in zip(use,bits,strict=True) if b)
            if on not in masks:
                base.append(tuple(-v if v in on else v for v in use))

    def clause(chosen,certificate):
        selected = {i+1 for i in chosen}
        out = set()
        for j,_ in certificate["weights"]:
            if j>=m:
                out.add(-1-chosen[j-m])
            else:
                a,b = pairs[j]
                d = int(a in selected)-int(b in selected)
                pos,neg = relative[j]
                out.update((pos,neg) if d==0 else (-pos,) if d==1 else (-neg,))
        return tuple(sorted(out,key=abs))

    values = read(LOW/"result.json")["cases"][index]["proofs"]
    bank = {clause(r["selected"],r["rule"]["rank"]) for r in values if r["rule"].get("rank") is not None}
    if index==2:
        extra = [p for path in (REL/"result.json",SHORT/"split.json") for c in read(path)["cases"] for p in c["fresh"]]
        extra += read(TRANS/"sat.json")["fresh"]
        for p in extra:
            assert tuple(p["clause"])==clause(p["selected"],p["certificate"])
            bank.add(tuple(p["clause"]))
    return n,flags,pairs,relative,base,bank,clause


def audit_one(answer,rows,ties,index,known,ctx,additional=()):
    n,flags,pairs,relative,base,bank,block = ctx
    bank = bank|set(additional)
    translation = answer["translated"]
    aux = n+2*len(ties)
    extra = []
    for i,(a,b) in enumerate(pairs):
        if ties[i]["policy"]==translation:
            extra.extend((-v,) for v in relative[i])
        elif a and b:
            extra.append(tuple(sorted({-a,-b})))
    drift = read(HERE.parent/"landing_skip_isomorph_controls/drift.json")["cases"][index]
    for step in drift["obligations"]:
        if step["window"]!=translation:
            extra.extend(tuple(v for i in chain for v in relative[i]) for chain in step["chains"])
    for table in read(SHORT/"result.json")["cases"][index]["entries"]:
        modes = table["cases"][int(table["window"]==translation)]["accepted"]
        sheet = []
        for mask in modes:
            on = set(mask["on"])
            aux += 1
            sheet.append(aux)
            extra.extend((-aux,(i+1 if i in on else -i-1)) for i in table["flags"])
        extra.append(tuple(sheet))
    assert list(map(list,extra))==answer["additional"] and aux==answer["top"]
    cap = answer["cap"]
    if not cap:
        count_limit = [(-v,) for v in range(1,n+1)]
        vars_ = aux
    else:
        count,raw = counter(n,cap)
        shift = aux-n
        count_limit = [tuple((v+shift if v>0 else v-shift) if abs(v)>n else v for v in x) for x in raw]
        vars_ = count+shift
    clauses = base+extra+sorted(bank)+count_limit
    assert len(clauses)==answer["initial_clauses"]
    proofs = []
    for c in answer["fresh"]:
        fresh = block(c["selected"],c["certificate"])
        assert fresh==tuple(c["clause"]) and fresh not in bank
        bank.add(fresh)
        clauses.append(fresh)
        proofs.append(dict(chosen=c["selected"],certificate=c["certificate"]))
    status = answer["status"]
    diagnostics = []
    for trial in answer["completions"]:
        s = trial["selected"]
        proofs.append(dict(chosen=s,certificate=None))
        diagnostics.append(dict(status="SURVIVES",limit=cap,survivor=s,visited=0))
        assert len(s)<=cap
    verify_rank(rows,ties,dict(available=flags,proofs=proofs,checks=diagnostics),None)
    report = dict(cap=cap,translation=translation,status=status,new=len(answer["fresh"]))
    if status=="VERIFIED_UNSAT":
        assert not diagnostics
        for name,digest in answer["verify"]["hashes"].items():
            assert sha(HERE/name)==digest
        stem = "cap"+answer["filename"]
        cnf,proof = HERE/(stem+".cnf"),HERE/(stem+".drat")
        header,*rows_ = cnf.read_text().splitlines()
        vals = [tuple(map(int,c.split())) for c in rows_]
        assert header==f"p cnf {vars_} {len(clauses)}"
        assert vals==[x+(0,) for x in clauses]
        trimmer = HERE.parent/"ordered_unsat_proof/drat-trim.exe"
        proof_check = subprocess.run([str(trimmer),str(cnf),str(proof)],capture_output=True,check=True,timeout=45)
        assert b"s VERIFIED" in proof_check.stdout
    elif status=="FULL_REPLAY":
        trial = answer["completions"][-1]
        result = trial["value"]
        ring,book = result["ring"],result["book"]
        decoded,mode = physical["decode"](rows,ties,ring,book)
        assert ring[:2]==[17,36] and result["code_hash"]==hashlib.sha256(bytes(decoded.values())).hexdigest()
        assert trial["selected"]==[i for i,w in enumerate(flags) if mode[tuple(w)]]
        assert len(set(decoded.values()))==result["used"]
        windows = read(TRANS/"result.json")["cases"][index]["windows"]
        for i,window in enumerate(windows):
            (p,a,b),(q,c,d) = window["cells"]
            shifts = {(ring.index(v)-ring.index(u))%83 for u,v in zip(rows[p][a:b],rows[q][c:d],strict=True)}
            assert (len(shifts)==1)==(translation==i)
        if known is not None:
            expected,expected_book,_ = physical["anchored"](known)
            report["planted_ring"] = ring==expected
            report["planted_book"] = book==expected_book
        report["emissions_verified"] = len(decoded)
    return report


def main():
    path = HERE/"result.json"
    result = read(path)
    for rel,digest in result["hashes"].items():
        assert sha(ROOT/rel)==digest
    raw = read(ROOT/"data/corpus.json")["full"]
    sources = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    ties = read(HERE.parent/"suffix_ring_all_inside/result.json")["retained"]
    data = [s["rows"] for s in sources]+[raw]
    contexts = [context(r,ties,i) for i,r in enumerate(data)]
    controls = []
    for i,answers in enumerate(result["controls"]):
        pending = []
        control = []
        for answer in answers:
            control.append(audit_one(answer,data[i],ties,i,sources[i],contexts[i],pending))
            pending.extend(tuple(p["clause"]) for p in answer["fresh"])
        controls.append(control)
    assert bool(result["target"])==all(c[-1]["status"]=="FULL_REPLAY" for c in controls)
    final = []
    passed = []
    for group in result["target"]:
        final.append([audit_one(a,raw,ties,2,None,contexts[2],passed) for a in group])
        passed.extend(tuple(p["clause"]) for a in group for p in a["fresh"])
    report = dict(status="PASS",result_sha256=sha(path),checker_sha256=sha(Path(__file__).resolve()),
                  controls=controls,target=final)
    (HERE/"audit.json").write_text(json.dumps(report,indent=2)+"\n",encoding="ascii")
    print(report)


if __name__=="__main__":
    main()
