"""Recheck each individual alleged head equality on every surviving chart geometry."""
import hashlib
import itertools
import json
from pathlib import Path
from wheel_joint_repeats import domains,rotate,allmask,match,links,windows,starts,panels

source=Path(__file__).with_name("wheel_joint_repeats.json")
grid=json.loads(source.read_bytes())
tests=links([6,0,2])
passes=[set() for _ in tests]
configs=[]
for b in range(1,42):
    for rec in grid[str(b)].values():
        for w,e,d in rec["free_configs"]:
            configuration=len(configs)
            configs.append([2*b,w,e,d])
            merged={}
            phases=[]
            for ct,events,s in zip(windows,(w,e),(0,d)):
                for c,values in domains(ct,b,events).items():
                    merged[c]=merged.get(c,allmask)&rotate(values,s)
                phase=[]
                for t in range(len(ct)):
                    phase.append(s);s=(s+(b if t in events else 42))%83
                phases.append(phase)
            assert match(merged)
            for n,((j,t),(k,u)) in enumerate(tests):
                c,v=windows[j][t],windows[k][u]
                dist=(phases[k][u]-phases[j][t])%83
                if (dist==0)!=(c==v):continue
                mask=merged[c]&rotate(merged[v],(-dist)%83)
                while mask:
                    bit=mask&-mask;mask-=bit
                    if match({**merged,c:bit,v:rotate(bit,dist)}):
                        passes[n].add(configuration)
                        break
pair_count=sum(not bool(a&b) for a,b in itertools.combinations(passes,2))
out=dict(configurations=configs,single=[dict(cells=[[panels[j],starts[j]+t] for j,t in pair],
                       compatible=sorted(s)) for pair,s in zip(tests,passes)],
         pair_separate_disjoint=pair_count,
         scope="Each tie individually tested by pinning both slots and matching all labels. A disjoint pair of surviving-configuration lists is sufficient to exclude their conjunction; intersecting sets do not guarantee simultaneous key.",
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (source,Path(__file__),Path(__file__).with_name("wheel_joint_repeats.py"))})
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
print(len(configs),[(i,len(s)) for i,s in enumerate(passes)],pair_count)
