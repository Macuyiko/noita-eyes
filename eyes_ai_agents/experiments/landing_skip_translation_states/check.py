import hashlib
import json
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read(path):
    return json.loads(path.read_bytes())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_windows(rows,geometry,joint):
    all_maps = []
    rings = []
    for w in geometry:
        p,a,b = w["cells"][0]
        r,c,d = w["cells"][1]
        mapping = list(zip(rows[p][a:b],rows[r][c:d],strict=True))
        all_maps.append(mapping)
        obstruction = w["obstruction"]
        if obstruction:
            assert obstruction["kind"]=="different_images"
            label, choices = obstruction["label"], obstruction["choices"]
            assert sorted({y for x,y in mapping if x==label})==choices and len(choices)>1
            for segment in w["inequalities"]:
                i = segment["boundary"]
                (x0,y0),(x1,y1) = mapping[i:i+2]
                raw = Counter([x0,y1])
                raw.subtract([x1,y0])
                assert segment["form"]==[[x,c] for x,c in sorted(raw.items()) if c]
        else:
            table = dict(mapping)
            assert len(table)==len(set(mapping))==len(set(table.values()))
            ring = []
            for start in sorted(set(table)-set(table.values())):
                while start in table:
                    ring.append(start)
                    start = table[start]
                ring.append(start)
            assert len(ring)==len(set(ring)) and set(ring)==set(table)|set(table.values())
            ring += sorted(set(range(83))-set(ring))
            positions = {x:i for i,x in enumerate(ring)}
            assert all((positions[y]-positions[x])%83==1 for x,y in mapping)
            rings.append(hashlib.sha256(bytes(ring)).hexdigest())
    excluded = []
    for w in joint:
        proof = w["proof"]
        if not proof:
            assert w["mask"] in (1,2,4) and w["collisions"]==0
            continue
        assert w["collisions"]>0
        total = Counter()
        for i,j,mult in proof["edges"]:
            assert w["mask"]>>i&1 and 1<=mult<83
            a,b = all_maps[i][0]
            c,d = all_maps[i][j]
            for label,sign in [(b,-1),(a,1),(d,1),(c,-1)]:
                total[label] += sign*mult
        x,y = proof["labels"]
        assert x!=y and {k:v%83 for k,v in total.items() if v%83}=={x:1,y:82}
        excluded.append(w["mask"])
    return dict(excluded=excluded,single_translation_placement_hashes=rings)


def main():
    path = HERE/"result.json"
    joint_path = HERE/"joint.json"
    geom,joint = read(path),read(joint_path)
    for recorded in (geom,joint):
        for rel,digest in recorded["hashes"].items():
            assert sha(ROOT/rel)==digest
    plants = read(HERE.parent/"suffix_ring_landing_skip/sources.json")
    corpus = read(ROOT/"data/corpus.json")["full"]
    checks = []
    for i,(r,g,j) in enumerate(zip([s["rows"] for s in plants]+[corpus],geom["cases"],joint["cases"],strict=True)):
        assert sum(map(len,r.values()))==1036
        check = verify_windows(r,g["windows"],j)
        if i<2:
            key = plants[i]["ring"]
            assert hashlib.sha256(bytes(key)).hexdigest()==geom["key_hashes"][i]
            assert g["control"]==dict(replayed=1009,double_skipped=0)
            assert check["excluded"]==list(range(1,8))
        else:
            assert check["excluded"]==[3,5,6,7] and len(check["single_translation_placement_hashes"])==3
        checks.append(check)
    audit = dict(status="PASS",geometry_sha256=sha(path),joint_sha256=sha(joint_path),cases=checks,
                 checker_sha256=sha(Path(__file__).resolve()))
    (HERE/"audit.json").write_text(json.dumps(audit,indent=2)+"\n",encoding="ascii")
    print(audit)


if __name__=="__main__":
    main()
