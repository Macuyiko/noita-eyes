"""Freeze one raw32 chart per surviving rate before inspecting its next read."""
import hashlib
import json
from pathlib import Path
from wheel_phase_cnf import planted,target,corpus

here=Path(__file__).resolve().parent
run=here/"wheel_phase_cnf.json"
audit=here/"wheel_phase_certify.json"
grid=json.loads(run.read_bytes())
final=json.loads(audit.read_bytes())
def following(rows,b,chart):
    chart={int(c):r for c,r in chart.items()}
    outcomes=[]
    for row in rows:
        s=0
        for c in row[:32]:
            delta=(chart[c]-s)%83
            assert delta<=41
            s=(s+(b if delta==0 else 42))%83
        c=row[32]
        if c in chart:
            outcomes.append("open" if (chart[c]-s)%83<=41 else "reject")
        else:
            possible=set(range(83))-set(chart.values())
            outcomes.append("unassigned" if any((v-s)%83<=41 for v in possible) else "reject")
    return outcomes

checks={}
for b in range(1,42):
    record=final.get(str(b),grid["ordered32"][str(b)])
    if record["result"] is True:
        checks[b]=following(target,b,record["chart"])
    else:assert record["certificate"]
plant,deck=planted(83,12,[len(r) for r in target],1712)
chart={int(k):v for k,v in grid["orderedPlant32"]["12"]["chart"].items()}
outcomes=following(plant,12,chart)
true={c:(42*(82-i))%83 for i,c in enumerate(deck)}
known=sum(true[c]==r for c,r in chart.items())
predictions=[]
inverse={v:c for c,v in chart.items()}
for row in plant:
    s0=s1=0
    for c in row[:32]:
        s0=(s0+(12 if true[c]==s0 else 42))%83
        s1=(s1+(12 if chart[c]==s1 else 42))%83
    heldout_head=(true[row[32]]-s0)%83
    prediction=inverse.get((heldout_head+s1)%83)
    predictions.append([prediction,row[32]])
out=dict(target=checks,plant_next=outcomes,planted_known_slots=[known,len(chart)],
         plant_known_input_predictions=predictions,
         scope="Fixed first available ordered-encoding chart except q=2 from separate audit. Per-panel eligibility of observed ciphertext at raw33, no plaintext supplied. Open/unassigned is not an exact label prediction; simultaneous completion not implied. Target corpus already exposed.",
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (run,audit,corpus,Path(__file__))})
Path(__file__).with_suffix(".json").write_text(json.dumps(out))
print("all-nine survive",sum("reject" not in r for r in checks.values()),"of",len(checks),"plant",known,len(chart),outcomes)
