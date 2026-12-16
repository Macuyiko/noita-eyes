import re
import runpy
from pathlib import Path


HERE = Path(__file__).resolve().parent
driver = runpy.run_path(str(HERE/"run.py"))
old = runpy.run_path(str(driver["OLD"]))
reduce_rows = runpy.run_path(str(driver["OLD"].with_name("quotient.py")))["reduce"]
load, sha, save = (driver[key] for key in ("load","sha","save"))


def audit():
    result_path = HERE/"result.json"
    result = load(result_path)
    for rel,digest in result["hashes"].items():
        assert sha((driver["ROOT"]/rel).read_bytes())==digest
    cases = load(old["DEPENDENCIES"])["cases"]
    source = load(old["SOURCE"])
    eqs = load(old["POLICY"])["retained"]
    datasets = [p["rows"] for p in source] + [load(old["CORPUS"])["full"]]
    projected = []
    for i,(case,preflight) in enumerate(zip(cases,result["preflight"],strict=True)):
        assert preflight["rank"]==case["policies"][-1]["rank"]
        basis = case["policies"][-1]["left_nullspace"]
        assert preflight["correction_only_rows"]==len(basis)
        assert preflight["active"]==len({x for e in case["equations"] for side in ("left","right") for x in e[side]})
        if i<2:
            key = source[i]["ring"]
            assert preflight["key_sha256"]==sha(bytes(key))
            assert old["replay"](datasets[i],key,eqs)==preflight["input_support"]
            assert preflight["pinned"]=="OPTIMAL"
            tail = [row[62:] for row in basis]
            pivots = reduce_rows(tail,31)
            free = set(range(31))-pivots.keys()
            determined = [idx+62 for idx,row in pivots.items() if all(tail[row][j]==0 for j in free)]
            projected.append(dict(rank=len(pivots),degrees=len(free),linear_fixed_suffix=determined))
    outcomes = result["outcomes"]
    assert [r["label"] for r in outcomes[:3]]==["control0","control1","eyes"]
    assert [r["label"] for r in outcomes[3:]]==(
        ["oracle0","oracle1"] if outcomes[2]["status"]=="NOT_RUN_CONTROL_GATE" else [])
    assert (outcomes[2]["status"]!="NOT_RUN_CONTROL_GATE")==all("ring" in r for r in outcomes[:2])
    phases = []
    for r in outcomes:
        label,status = r["label"],r["status"]
        logfile = HERE/f"{label}.log"
        if status=="NOT_RUN_CONTROL_GATE":
            assert not logfile.exists()
            phases.append(dict(label=label,status=status))
            continue
        raw = logfile.read_bytes()
        assert r["log_sha256"]==sha(raw)
        log = raw.decode("ascii")
        limit = 15 if label.startswith("oracle") else 30 if label=="eyes" else 20
        assert "num_search_workers: 16" in log and "random_seed: 940" in log
        assert re.search(rf"max_time_in_seconds: {limit}\b",log)
        for field in ("status","branches","conflicts"):
            assert re.findall(rf"(?m)^{field}: (\w+)",log)==[str(r[field])]
        start = re.findall(r"Starting search at ([0-9.]+)s",log)
        phase = dict(label=label,status=status,start=float(start[0]) if start else None,
                     wall=r["wall"],branches=r["branches"],conflicts=r["conflicts"],supplied=r["supplied"])
        assert r["supplied"]==(62 if label.startswith("oracle") else 0)
        if "ring" in r:
            i = 2 if label=="eyes" else int(label[-1])
            ring = r["ring"]
            assert r["ring_sha256"]==sha(bytes(ring))
            assert old["replay"](datasets[i],ring,eqs)==r["input_support"]
            selected = cases[i]["equations"]
            pairs = [(tuple(e["left"]),tuple(e["right"])) for e in selected]
            assert driver["gaps"](ring,pairs)==r["returned_omissions"]
            if i<2:
                planted = driver["gaps"](source[i]["ring"],pairs)
                differences = [k for k,x in enumerate(planted) if r["returned_omissions"][k]!=x]
                assert all(k>=r["supplied"] for k in differences)
                phase.update(active_positions_agree=r["active_positions_agree"], differences_from_plant=differences)
        phases.append(phase)
    audit = dict(status="PASS", phases=phases,oracle_linear_projection=projected,
                 result_sha256=sha(result_path.read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()))
    save(HERE/"audit.json",audit)
    print(audit)


if __name__=="__main__":
    audit()
