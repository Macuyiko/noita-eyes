"""Bound plaintext mismatches using only per-label emitting states and reversibility."""
import hashlib,json,itertools
from pathlib import Path
here=Path(__file__).resolve().parent
src=here.parent/'data/corpus.json'
charts=here/'rare_state_balance.json'
rows=json.loads(src.read_bytes())['full']
windows=[('E2',39,'E2',74,32),('E4',57,'E5',58,33),('E4',68,'E5',69,30),('E4',68,'W4',71,34)]
def bound(dom,w):
    a,i,b,j,n=w
    def options(name,k):
        prev,c=rows[name][k-1:k+1]
        return dom[c]-dom[prev]
    layers=[[(s,t) for s in options(a,i+h) for t in options(b,j+h)] for h in range(n+1)]
    def cost(u,v,equal_output):
        if u[0]==u[1] and equal_output:
            return 0 if v[0]==v[1] else n+1
        if u[0]==u[1] or v[0]==v[1]:
            return 1
        return 0
    # Different outputs from the same state require different input. Equal
    # inputs cannot merge distinct states. Track the minimum across all paths.
    scores={v:0 for v in layers[0]}
    for h in range(n):
        scores={v:min(val+cost(u,v,rows[a][i+h]==rows[b][j+h]) for u,val in scores.items()) for v in layers[h+1]}
    forced=[]
    for h,layer in enumerate(layers):
        if all(s==t for s,t in layer):
            coords=[i+h,j+h]
            forced.append(dict(offset=h,positions=coords,states=layer,eyes=[rows[a][coords[0]-1:coords[0]+1],rows[b][coords[1]-1:coords[1]+1]]))
    return dict(minimum=min(scores.values()),forced_common=forced)
results={}
for rec in json.loads(charts.read_bytes())['results']:
    dom=[{s for s,row in enumerate(rec['table']['table']) if str(c) in row} for c in range(83)]
    results[rec['index']]=[bound(dom,w) for w in windows]
keyfile=here/'rare_state_joint_matching.json'
known=json.loads(keyfile.read_bytes())['results']['14']['decoded']
for w,r in zip(windows,results[25]):
    a,i,b,j,n=w
    assert sum(x!=y for x,y in zip(known[a][i:i+n],known[b][j:j+n]))>=r['minimum']
report=dict(windows=windows,results=results,coords='raw0 full corpus; local bounds, observed domain charts fixed',
            hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (src,charts,keyfile,Path(__file__))})
(here/'rare_state_repeat_bounds.json').write_text(json.dumps(report,indent=2))
print(results[25])
