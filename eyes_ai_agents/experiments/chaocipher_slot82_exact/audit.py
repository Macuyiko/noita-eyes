from hashlib import sha256
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
dense = json.loads((here/"result.json").read_bytes())
saved = json.loads((here/"incremental.json").read_bytes())
for report in (dense,saved):
    for name,digest in report["hashes"].items():
        assert sha256((root/name).read_bytes()).hexdigest()==digest
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]


def literal(case,row):
    initial = case["key"]
    active = set(case["active"])
    assert sorted(initial)==list(range(83))
    assert all((r+d)%83 not in active for r in active for d in (1,2,3))
    front = initial.copy()
    back = list(range(83))
    code = []
    for eye in row:
        match = next((j for j,r in enumerate(back) if r in active and front[j]==eye),None)
        if match is None:
            break
        code.append(back[match])
        front = front[match:]+front[:match]
        moved = front.pop(1)
        front = front[:41]+[moved]+front[41:]
        back = back[match+1:]+back[:match+1]
        moved = back.pop(2)
        back.append(moved)
    assert code[:32]==case["reads"]
    assert len(code)==32+case["flank"]
    return len(code)-32


audit = {}
for name,row in (("plant",dense["plant_row"]),("actual",rows["W1"][20:])):
    case = saved[name]
    if case and case["status"]=="SAT":
        audit[name] = dict(flank=literal(case,row),active=len(case["active"]))
    else:
        audit[name] = None if case is None else case["status"]
print(audit)
(here/"audit.json").write_text(json.dumps(audit,indent=2)+"\n")
