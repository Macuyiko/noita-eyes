import hashlib
import itertools
import json
import random
import sys
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; PRIOR=ROOT/'experiments/affine_line_transport'
sys.path.insert(0,str(PRIOR))
import run as geometry
import parallel as Q

def digest(x): return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,value): (HERE/name).write_text(json.dumps(value,indent=2)+'\n')

def enumerate_cases(direct,n=83):
    fixed={x for x,y in direct[3].items() if x==y}
    moved={x for x,y in direct[3].items() if x!=y}|{y for x,y in direct[3].items() if x!=y}
    out=[]
    for pair in itertools.combinations(range(n),2):
        extra=set(pair)
        if any((x in extra)!=(y in extra) for op in direct for x,y in op.items()): continue
        base=fixed-extra
        if len(base) not in [8,9]: continue
        if any(x in direct[3] and direct[3][x]!=x for x in extra): continue
        missing=[None] if len(base)==9 else [x for x in range(n) if x not in fixed|extra|moved]
        for point in missing:
            axis=base|({point} if point is not None else set())
            assert len(axis)==9
            out.append(dict(extras=list(pair),ninth=point,axis=sorted(axis)))
    return out

def branch_maps(direct,case):
    extra=set(case['extras']); ops=[{x:y for x,y in op.items() if x not in extra} for op in direct]
    for x in case['axis']:
        assert x not in ops[3] or ops[3][x]==x
        assert x not in ops[3].values() or ops[3].get(x)==x
        ops[3][x]=x
    assert all(len(op)==len(set(op.values())) for op in ops)
    return ops+[{y:x for x,y in op.items()} for op in ops]

def run_case(direct,case,point=None):
    ops=branch_maps(direct,case); seeds,directions=Q.seeded(ops,set(case['axis']))
    start=time.monotonic(); result=Q.closure(ops,seeds,directions,cap=20000)
    Q.replay(result,ops,seeds,directions,point)
    return dict(case=case,seeds=[sorted(s) for s in seeds],direction_seeds=directions,result=result,seconds=time.monotonic()-start)

def controls():
    result=[]
    add,neg,mul=geometry.add,geometry.neg,geometry.mul
    points=[(x,y) for x in range(9) for y in range(9)]
    for j in range(8):
        rng=random.Random(674000+j); labels=rng.sample(range(83),83); point=dict(zip(labels[:81],points)); label={p:x for x,p in point.items()}; extras=set(labels[81:])
        axis={label[x,0] for x in range(9)}; missing=next(iter(sorted(axis))) if j%2==0 else min(extras)
        fixed=(axis|extras)-{missing}; assert len(fixed)==10
        a=1 if j%4<2 else 3; b=1
        def stutter(pt):
            x,y=pt; return add(x,mul(b,y)),mul(a,y)
        start=label[0,1]; middle=label[stutter((0,1))]; end=label[stutter(stutter((0,1)))]; assert len({start,middle,end})==3
        other=next(x for x in labels[:81] if point[x][1] and x not in {start,middle,end} and label[stutter(point[x])] not in {start,middle,end})
        direct=[]
        for _ in range(3):
            while True:
                aa,bb,cc,dd=[rng.randrange(9) for _ in range(4)]
                if add(mul(aa,dd),neg(mul(bb,cc))): break
            u,v=rng.randrange(9),rng.randrange(9); op={}
            for x in rng.sample(labels[:81],35):
                px,py=point[x]; dest=(add(add(mul(aa,px),mul(bb,py)),u),add(add(mul(cc,px),mul(dd,py)),v)); op[x]=label[dest]
            e=sorted(extras); swap=rng.randrange(2)
            op[e[0]]=e[swap]; op[e[1]]=e[1-swap]; direct.append(op)
        direct.append({**{x:x for x in fixed},start:middle,middle:end,other:label[stutter(point[other])]})
        cases=enumerate_cases(direct); wanted=next(c for c in cases if set(c['extras'])==extras and set(c['axis'])==axis)
        trial=run_case(direct,wanted,point); assert trial['result']['status']=='FIXED_POINT'
        result.append(dict(seed=674000+j,direct=direct,point={str(x):list(p) for x,p in point.items()},extras=sorted(extras),axis=sorted(axis),partition_cases=len(cases),trial=trial))
        print('control',j,trial['seconds'],len(trial['result']['proof']),flush=True)
    return result

def main():
    tested=controls(); save('controls.json',tested)
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full']; assert len(rows)==9 and sum(map(len,rows.values()))==1036
    ops,_,component=geometry.maps(rows); direct=ops[:4]; cases=enumerate_cases(direct); assert len(cases)==90
    assert len({tuple(c['extras']) for c in cases})==23
    save('cases.json',cases); results=[]; start=time.monotonic()
    for j,case in enumerate(cases):
        if time.monotonic()-start>600: break
        results.append(run_case(direct,case))
        if j%10==0: print('target',j+1,results[-1]['result']['status'],'elapsed',time.monotonic()-start,flush=True)
    save('target.json',dict(results=results,unstarted=cases[len(results):],seconds=time.monotonic()-start))
    statuses={status:sum(r['result']['status']==status for r in results) for status in sorted({r['result']['status'] for r in results})}
    paths=[ROOT/'data/corpus.json',PRIOR/'run.py',PRIOR/'parallel.py',PRIOR/'extras.json',HERE/'PLAN.md',Path(__file__),HERE/'controls.json',HERE/'cases.json',HERE/'target.json']
    save('result.json',dict(case_count=len(cases),completed=len(results),statuses=statuses,unstarted=len(cases)-len(results),
        hashes={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}))
    print(statuses,'unstarted',len(cases)-len(results),flush=True)

if __name__=='__main__': main()
