"""Literal audit of the physical keys seeded by the relaxation."""
from hashlib import sha256
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
spec=spec_from_file_location("common_audit",ROOT/"experiments/naugam_common_key/audit.py")
verify=module_from_spec(spec)
spec.loader.exec_module(verify)


def main():
    src=ROOT/"data/corpus.json"
    rows=json.loads(src.read_bytes())["full"]
    assert sum(map(len,rows.values()))==1036
    prior=ROOT/"experiments/naugam_common_key/result.json"
    previous=json.loads(prior.read_bytes())["cases"]
    file=HERE/"seed_result.json"
    experiment=json.loads(file.read_bytes())
    assert all(sha256((ROOT/p).read_bytes()).hexdigest()==h
               for p,h in experiment["hashes"].items())
    records={}
    for name,case in experiment["results"].items():
        base=previous[name]
        data=base.get("data") or {n:r[int(name[3]):] for n,r in rows.items()}
        assert len(case["trials"])==4 and case["distinct"]==64
        for trial in case["trials"]:
            assert verify.audit(trial|{"limits":base["limits"]},data)==trial["stages"][-1][2]
            assert sorted(trial["seed"])==list(range(83))
        index=min(range(len(case["trials"])),key=lambda i:4*case["trials"][i]["illegal"]
                  +0.08*case["trials"][i]["distance"])
        assert index==case["selected"]
        trial=case["trials"][index]
        old=base["trials"][base["selected"]]
        records[name]=dict(physical_illegal=trial["illegal"],random_illegal=old["illegal"],
                           reserve_illegal=sum(v["reserve_illegal"] for v in trial["status"].values()),
                           prefixes={n:v["first"] for n,v in trial["status"].items()})
        print(name,records[name])
    paths=(src,prior,file,ROOT/"experiments/naugam_common_key/audit.py",Path(__file__))
    data=dict(records=records,hashes={str(p.relative_to(ROOT)):sha256(p.read_bytes()).hexdigest()
                                    for p in paths})
    (HERE/"seed_audit.json").write_text(json.dumps(data,indent=2)+"\n")


if __name__=="__main__":
    main()
