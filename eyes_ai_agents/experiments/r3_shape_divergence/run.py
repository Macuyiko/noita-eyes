"""Test a common trigger history with a free common deck at raw 3."""

import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PRIOR = HERE.parent/"r3_opening_clock"
sys.path.insert(0,str(PRIOR))
from run import CORPUS, horizon, valid_strides


def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    data = json.loads(CORPUS.read_bytes())
    rows = [data["full"][p] for p in data["names"]]
    assert sum(map(len,rows)) == 1036
    limit = min(map(len,rows))
    stop = next((i for i in range(3,limit) if len({r[i] for r in rows}) == 1),limit)
    assert stop > 10
    clock_views = [row[2:stop] for row in rows]
    result = {}
    for width in (27,37):
        tested = {}
        for stride in valid_strides(width):
            boundary = horizon(clock_views,width,stride)
            assert boundary["hall"] and boundary["stop"]+2 < stop
            tested[stride] = boundary
        result[width] = tested
        print(width,sorted({r["stop"]+2 for r in tested.values()}),flush=True)
    controls = json.loads((PRIOR/"result.json").read_bytes())["controls"]
    checks = []
    for c in controls:
        width,stride = c["width"],c["stride"]
        fresh = horizon([row[2:] for row in c["rows"]],width,stride)
        assert fresh["hall"] is None
        checks.append(fresh)
    files = (CORPUS,Path(__file__),HERE/"PLAN.md",PRIOR/"run.py",PRIOR/"result.json")
    report = dict(first=3,heterogeneous_stop=stop,results=result,controls=checks,
                  hashes={str(p.relative_to(ROOT)):digest(p) for p in files})
    (HERE/"result.json").write_text(json.dumps(report,separators=(",",":")),encoding="utf-8")


if __name__ == "__main__":
    main()
