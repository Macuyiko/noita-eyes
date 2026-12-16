import hashlib
import json
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parents[1]
result = json.loads((here/"result.json").read_bytes())
for file,digest in result["hashes"].items():
    assert hashlib.sha256((root/file).read_bytes()).hexdigest()==digest
rows = json.loads((root/"data/corpus.json").read_bytes())["full"]
policies = {p["name"]:p["groups"] for p in json.loads(
    (root/"experiments/xgak_policy_closure/result.json").read_bytes())["policies"]}
total = 0
for entry in result["results"]:
    states = {}
    for n,row in rows.items():
        phase = 0
        positions = list(range(83))
        for t,v in enumerate(row[1:],1):
            states[n,t] = (v,phase,positions[:])
            d = entry["d"]*(-1 if phase and entry["reverse"] else 1)
            w = (v+d)%83
            positions = [w if a==v else v if a==w else a for a in positions]
            phase ^= v==27
    for name,witness in entry["witnesses"].items():
        assert witness is not None
        cards = set(witness["cards"])
        constraints = []
        for group in policies[name]:
            for phase in (0,1):
                members = [(v,pos) for n,t in group for v,q,pos in [states[n,t+1]] if q==phase]
                if not members:
                    continue
                if any(v in cards for v,_ in members):
                    assert all(v in cards for v,_ in members)
                    constraints.extend((members[0],m) for m in members[1:])
        for slot in range(83):
            assigned = {witness["root"]:slot}
            old_length = 0
            rejected = False
            while len(assigned)!=old_length and not rejected:
                old_length = len(assigned)
                for (a,p),(b,q) in constraints:
                    if a in assigned:
                        target = q.index(p[assigned[a]])
                        if assigned.setdefault(b,target)!=target:
                            rejected = True
                            break
                    if b in assigned:
                        target = p.index(q[assigned[b]])
                        if assigned.setdefault(a,target)!=target:
                            rejected = True
                            break
                if len(set(assigned.values()))!=len(assigned):
                    rejected = True
            assert rejected
        total += 1
print("PASS independent physical replay of",total,"empty domains")
