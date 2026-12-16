import gzip
import hashlib
import importlib.util
import itertools
import json
import time
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; PRIOR=ROOT/'experiments/affine_axis_completion'
HELPER=ROOT/'experiments/affine_axis_direction/run.py'
spec=importlib.util.spec_from_file_location('frozen_direction',HELPER)
B=importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
X=B.X; Q=B.Q; F=B.F
def save(name,value): (HERE/name).write_text(json.dumps(value,indent=2)+'\n')

def primitive():
    checked=0; counts=Counter()
    for a in range(1,9):
        for b in range(9):
            if a==2 or (a,b)==(1,0): continue
            u=(b,F.add(a,F.neg(1)))
            for x in range(9):
                for y in range(1,9):
                    meeting=[]
                    for c in range(9):
                        v=(F.add(c,F.neg(x)),F.neg(y))
                        if F.add(F.mul(u[0],v[1]),F.neg(F.mul(u[1],v[0])))==0: meeting.append(c)
                    assert len(meeting)==(0 if a==1 else 1)
                    checked+=1; counts[len(meeting)]+=1
    return dict(normal_forms=62,off_axis_cases=checked,intersection_counts=dict(counts))

def trial(direct,case,first,second,point=None):
    ops=X.branch_maps(direct,case); seeds,directions=Q.seeded(ops,set(case['axis'])); assert len(seeds)==3
    assert first in case['axis'] and second in case['axis']; seeds[1].add(first); seeds[2].add(second)
    result=Q.closure(ops,seeds,directions,cap=20000); Q.replay(result,ops,seeds,directions,point)
    return dict(case=case,first=first,second=second,seeds=[sorted(s) for s in seeds],direction_seeds=directions,result=result)

def controls():
    out=[]
    for i,plant in enumerate(json.loads((PRIOR/'controls.json').read_bytes())):
        direct=[{int(x):y for x,y in op.items()} for op in plant['direct']]; case=plant['trial']['case']; point={int(x):tuple(p) for x,p in plant['point'].items()}
        ops=X.branch_maps(direct,case); seeds,directions=Q.seeded(ops,set(case['axis'])); intersections=[]
        for seed in seeds[1:]: intersections.append([x for x in case['axis'] if F.collinear([point[y] for y in seed|{x}])])
        if i%4<2:
            assert intersections==[[],[]]; out.append(dict(index=i,kind='SHEAR',intersections=intersections))
        else:
            assert all(len(found)==1 for found in intersections)
            result=trial(direct,case,intersections[0][0],intersections[1][0],point); assert result['result']['status']=='FIXED_POINT'
            out.append(dict(index=i,kind='NON_SHEAR',intersections=intersections,trial=result))
    return out

def main():
    basics=primitive(); save('primitive.json',basics); tested=controls(); save('controls.json',tested); print('finite intersection/control checks PASS',flush=True)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; assert sum(map(len,rows.values()))==1036; direct=X.geometry.maps(rows)[0][:4]
    cases=[r['case'] for r in json.loads((PRIOR/'target.json').read_bytes())['results'] if r['result']['status']=='FIXED_POINT']; assert len(cases)==84
    summary=[Counter() for _ in cases]; statuses=Counter(); content=hashlib.sha256(); count=0; start=time.monotonic()
    with gzip.open(HERE/'target.jsonl.gz','wb') as stream:
        for i,case in enumerate(cases):
            for first,second in itertools.product(case['axis'],repeat=2):
                if time.monotonic()-start>600: break
                record=trial(direct,case,first,second); record['index']=i
                raw=(json.dumps(record,sort_keys=True,separators=(',',':'))+'\n').encode(); stream.write(raw); content.update(raw)
                status=record['result']['status']; summary[i][status]+=1; statuses[status]+=1; count+=1
            if sum(summary[i].values())<81: break
            if i%10==0: print('axis cases',i+1,'branches',count,'elapsed',time.monotonic()-start,flush=True)
    save('summary.json',dict(total_branches=6804,completed=count,unstarted=6804-count,seconds=time.monotonic()-start,statuses=dict(statuses),
        per_axis=[dict(case=case,statuses=dict(stats),completed=sum(stats.values())) for case,stats in zip(cases,summary)],uncompressed_sha256=content.hexdigest()))
    paths=[ROOT/'data/corpus.json',HELPER,ROOT/'experiments/affine_stutter_orders/run.py',PRIOR/'run.py',PRIOR/'controls.json',PRIOR/'target.json',PRIOR/'audit.py',PRIOR/'audit.json',
        ROOT/'experiments/affine_axis_direction/target.json',ROOT/'experiments/affine_axis_direction/audit.json',ROOT/'experiments/affine_line_transport/run.py',ROOT/'experiments/affine_line_transport/parallel.py',
        HERE/'PLAN.md',Path(__file__),HERE/'primitive.json',HERE/'controls.json',HERE/'target.jsonl.gz',HERE/'summary.json']
    save('result.json',dict(completed=count,unstarted=6804-count,statuses=dict(statuses),hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))
    print(dict(statuses),'unstarted',6804-count,flush=True)

if __name__=='__main__': main()
