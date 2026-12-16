"""Forward enumeration for E2 pre-window observations, with independent panel phases."""
import hashlib
import itertools
import json
from pathlib import Path
from wheel_joint_repeats import allmask,corpus,domains,match,ordinary,rotate,rows,windows

base=Path(__file__).resolve().parent
prior=base/"wheel_joint_single_ties.json"
configs=json.loads(prior.read_bytes())["configurations"]

def allowed(ct,b,end,domain):
    for mask in range(1<<len(ct)):
        count=mask.bit_count()
        s=(end-42*(len(ct)-count)-b*count)%83
        merged=domain.copy()
        for i,c in enumerate(ct):
            event=mask>>i&1
            merged[c]=merged.get(c,allmask)&((1<<s) if event else ordinary[s])
            if not merged[c]:break
            s=(s+(b if event else 42))%83
        else:
            assert s==end
            if match(merged):return True
    return False

levels=[[] for _ in range(7)]
next_labels=set()
certificates=[]
for j,(q,w,e,d) in enumerate(configs):
    b=q//2
    dom=domains(windows[0],b,w)
    for c,v in domains(windows[1],b,e).items():
        dom[c]=dom.get(c,allmask)&rotate(v,d)
    for length in range(7):
        if not allowed(rows["E2"][35-length:35],b,d,dom):break
        levels[length].append(j)
    if j in levels[5]:
        assert b==32 and d==11 and dom[48]==1<<7
        # A read of slot r ends at one of r+1,...,r+41. For raw29
        # to read 48, work backward from raw35 across the five later reads.
        counts=[k for k in range(6) if 1<=(d-42*(5-k)-b*k-7)%83<=41]
        assert counts==[5]
        first=(d-5*b)%83
        assert not dom[rows["E2"][30]]&(1<<first)
        certificates.append(dict(config=j,slot48=7,required_following_specials=5,required_slot66=first))
        for label in range(83):
            if label not in next_labels and allowed([label]+rows["E2"][30:35],b,d,dom):next_labels.add(label)
out=dict(levels=levels,certificates=certificates,allowed_raw29=sorted(next_labels),actual_raw29=rows["E2"][29],
         actual_raw34=rows["E2"][34],scope="Three exceptions total only within original W1[30,90),E2[35,98). Enumerate all binary event words without restriction in E2[35-length,35); full joint root-slot matching with known relative rotation. No shared opening and no isomorph plaintext ties. Candidate E2 raw29 labels assessed with raw30:35 fixed. All exposed.",
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (prior,corpus,base/"wheel_joint_repeats.py",Path(__file__))})
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
print(list(map(len,levels)),len(next_labels),out["actual_raw29"],out["actual_raw34"])
