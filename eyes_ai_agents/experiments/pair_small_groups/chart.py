import hashlib
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
receipt=json.loads((HERE/'result.json').read_bytes());eligible=set(range(83))
for mapping in receipt['maps']:
    for x,y in mapping.items():
        x=int(x)
        if x!=y:
            eligible.discard(x);eligible.discard(y)
def charts(allowed):
    retained=[]
    for a in range(1,83):
        for b in range(83):
            auxiliary=[x for x in range(83) if (a*x+b)%83>=78]
            assert len(auxiliary)==5
            if set(auxiliary)<=allowed:
                retained.append(dict(a=a,b=b,auxiliary=auxiliary))
    return retained

control={9,44,56,68,80}  # inverse7=12 gives these preimages of78..82.
control_retained=charts(control)
assert dict(a=7,b=19,auxiliary=sorted(control)) in control_retained
retained=charts(eligible)
out=dict(scope='Static-auxiliary pivot prototype only; arbitrary keyed pair charts remain open',
         eligible=sorted(eligible),charts_tested=6806,retained=retained,
         positive_control=dict(eligible=sorted(control),retained=control_retained),
         hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
                 (HERE/'result.json',HERE/'CHART_PLAN.md',Path(__file__))})
(HERE/'chart.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print('eligible',sorted(eligible),'retained packed affine charts',len(retained))
