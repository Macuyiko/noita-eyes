"""Replay each clock boundary with literal rotated deck indices."""

import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"r3_opening_clock"
sys.path.insert(0,str(PRIOR))
from audit import check_boundary


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    raw = (HERE/"result.json").read_bytes()
    report = json.loads(raw)
    for p,h in report["hashes"].items():
        assert sha((ROOT/p).read_bytes()) == h
    data = json.loads((ROOT/"data/corpus.json").read_bytes())
    rows = [data["full"][n] for n in data["names"]]
    assert sum(map(len,rows)) == 1036
    assert report["first"] == 3
    stop = report["heterogeneous_stop"]
    distinct = [len(set(col)) for col in zip(*rows)]
    assert all(n > 1 for n in distinct[3:stop])
    assert stop == len(distinct) or distinct[stop] == 1
    count = 0
    for width,tests in report["results"].items():
        k = int(width)
        valid = [s for s in range(1,83) if not (set(range(1,k)) & {(i+s)%83 for i in range(k)})]
        assert valid == list(map(int,tests))
        for s,r in tests.items():
            assert r["hall"] and r["stop"]+2 < stop
            check_boundary([row[2:stop] for row in rows],k,int(s),r)
            count += 1
    prior = json.loads((PRIOR/"result.json").read_bytes())
    for plant,result in zip(prior["controls"],report["controls"],strict=True):
        check_boundary([row[2:] for row in plant["rows"]],plant["width"],plant["stride"],result)
        assert result["hall"] is None
    payload = dict(status="PASS",result_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),
                   certified_boundaries=count,controls=len(report["controls"]))
    (HERE/"audit.json").write_text(json.dumps(payload,indent=2),encoding="utf-8")
    print(payload)


if __name__ == "__main__":
    main()
