"""Common orbit membership and an eight-equality clock-period obstruction."""
import hashlib
import json
from pathlib import Path
from collections import defaultdict
from seven_two_rings import build,policy,rows,src,prior
from repeat_supported_squares import closure
here=Path(__file__).parent
anchors=[(("W1",30),("E2",35)),(("E4",84),("E5",85)),
         (("W1",34),("W1",64)),(("E4",90),("W4",93)),
         (("W1",34),("E2",39)),(("E2",39),("E2",74)),
         (("W1",10),("E2",10)),(("E4",9),("E5",9))]
def at(v):return rows[v[0]][v[1]]
assert [[at(x),at(y)] for x,y in anchors]==[[21,40],[40,21],[26,67],[26,21],[26,16],[16,42],[42,42],[40,40]]
base=policy()
assert {tuple(sorted(v)) for v in anchors[:6]}<=set(base)
# Distinct cards sharing a read head in different panels must be in the same
# cycle if the panel setup preserves the cycles' label memberships.
connect=closure([(at(x),at(y)) for x,y in anchors])
assert len({connect(c) for c in (21,40,26,67,16,42)})==1
assert all(30%L==0 for L in range(1,84) if 6%L==0)
connect=closure([(at(x),at(y)) for x,y in base])
blocks=defaultdict(list)
for c in range(83):blocks[connect(c)].append(c)
principal=[blocks[connect(c)] for c in (10,19,26)]
assert list(map(len,principal))==[14,7,7]
if __name__=="__main__":
    tests=[]
    for i in (6,7):
        found=None
        for n in [31]+[k for k in range(1,42) if k!=31]:
            r=build(rows,base+[anchors[i]],n,4,"binary")
            if "ring" in r:found=r;break
        print("opening",i, bool(found),flush=True);tests.append(dict(i=i,witness=found))
    omit=[]
    for j in range(len(anchors)):
        for n in (41,6,3,2,1,7,31):
            r=build(rows,anchors[:j]+anchors[j+1:],n,5)
            if "ring" in r:break
        omit.append(r)
    print("minimal physical controls",[r["status"] for r in omit],flush=True)
    path=Path(__file__)
    path.with_suffix(".json").write_text(json.dumps(dict(anchors=anchors,labels=[[at(x),at(y)] for x,y in anchors],principal=principal,full_policy_one_opening=tests,leave_one_anchor_out=omit,scope="Common cycle orders, arbitrary panel-specific phases, same fixed move on every body input. Period proof independent of number of cycles. General commuting orbit-separation bound instead uses all weak ties and the additional E4 raw96/W4 raw99 tie.",hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,prior,path,here/"seven_two_rings.py",here/"repeat_supported_squares.py")})))
