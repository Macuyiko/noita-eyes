import hashlib
import importlib.util
import json
import math
import time
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; PRIOR=ROOT/'experiments/affine_axis_completion'
HELPER=ROOT/'experiments/affine_stutter_orders/run.py'
spec=importlib.util.spec_from_file_location('frozen_period',HELPER)
B=importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
X=B.X; Q=X.Q; F=X.geometry
def save(name,value): (HERE/name).write_text(json.dumps(value,indent=2)+'\n')

def same_direction(result,a=0,b=1):
    parent=[]
    def root(i):
        while parent[i]!=i: i=parent[i]
        return i
    for event in result['proof']:
        if event['kind']=='line': parent.append(len(parent))
        else: parent[root(event['right'])]=root(event['left'])
    return root(a)==root(b)

def classification():
    out=[]
    for a in range(1,9):
        for b in range(9):
            if a==2 or (a,b)==(1,0): continue
            permutation=[F.add(x,F.mul(b,y))*9+F.mul(a,y) for x in range(9) for y in range(9)]
            shape=B.cycle_type(permutation); order=math.lcm(*(length for length,count in shape))
            direction=(b,F.add(a,F.neg(1))); parallel=direction[1]==0
            assert (order==3)==parallel and order in [3,4,8]
            out.append(dict(a=a,b=b,order=order,axis_parallel=parallel))
    assert len(out)==62; return out

def shear(direct,case,point=None):
    ops=X.branch_maps(direct,case); completed,added,failure=B.period(ops[3],3,set(case['axis'])); assert failure is None
    ops[3]=completed; ops=ops[:4]+[{y:x for x,y in op.items()} for op in ops[:4]]
    seeds,directions=Q.seeded(ops,set(case['axis'])); assert len(seeds)>=2; directions=directions+[(0,1)]
    result=Q.closure(ops,seeds,directions,cap=20000); Q.replay(result,ops,seeds,directions,point)
    return dict(case=case,added=added,seeds=[sorted(s) for s in seeds],direction_seeds=directions,result=result)

def main():
    classified=classification(); save('classification.json',classified); controls=[]
    fixtures=json.loads((PRIOR/'controls.json').read_bytes())
    for j,plant in enumerate(fixtures):
        direct=[{int(x):y for x,y in op.items()} for op in plant['direct']]; case=plant['trial']['case']; point={int(x):tuple(p) for x,p in plant['point'].items()}
        if j%4<2:
            trial=shear(direct,case,point); assert trial['result']['status']=='FIXED_POINT'; controls.append(dict(index=j,kind='SHEAR',trial=trial))
        else:
            assert not same_direction(plant['trial']['result']); controls.append(dict(index=j,kind='SEMISIMPLE',axis_displacement_equal=False))
    save('controls.json',controls)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; assert sum(map(len,rows.values()))==1036; direct=X.geometry.maps(rows)[0][:4]
    survivors=[r for r in json.loads((PRIOR/'target.json').read_bytes())['results'] if r['result']['status']=='FIXED_POINT']; assert len(survivors)==84
    records=[]; start=time.monotonic()
    for i,old in enumerate(survivors):
        if time.monotonic()-start>600: break
        trial=shear(direct,old['case']); equal=same_direction(old['result'])
        records.append(dict(index=i,case=old['case'],shear=trial,semisimple_status='DIRECTION_CONTRADICTION' if equal else 'NO_FORCED_EQUALITY'))
    save('target.json',dict(records=records,unstarted=[r['case'] for r in survivors[len(records):]],seconds=time.monotonic()-start))
    stats=dict(shear=dict(Counter(r['shear']['result']['status'] for r in records)),semisimple=dict(Counter(r['semisimple_status'] for r in records)))
    paths=[ROOT/'data/corpus.json',HELPER,PRIOR/'run.py',PRIOR/'target.json',PRIOR/'controls.json',PRIOR/'audit.py',PRIOR/'audit.json',
        ROOT/'experiments/affine_line_transport/run.py',ROOT/'experiments/affine_line_transport/parallel.py',HERE/'PLAN.md',Path(__file__),HERE/'classification.json',HERE/'controls.json',HERE/'target.json']
    save('result.json',dict(completed=len(records),unstarted=84-len(records),stats=stats,hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))
    print(stats,'unstarted',84-len(records),flush=True)

if __name__=='__main__': main()
