import importlib.util
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('register_core',HERE/'run.py')
core=importlib.util.module_from_spec(spec);spec.loader.exec_module(core)

@core.njit
def minimum(matrix):
    best=84;key=(0,0,0)
    for r in range(1,83):
        for a in range(83):
            for b in range(83):
                seen=core.np.zeros(83,core.np.bool_);count=0
                for t in range(len(matrix)):
                    c,y,x=matrix[t]
                    code=(c-r*x-a*y*y-b*y)%83
                    if not seen[code]:
                        seen[code]=True;count+=1
                        if count>=best:
                            break
                if count<best:
                    best=count;key=(r,a,b)
    return best,key

def solve(rows,start):
    coordinates,matrix=core.cells(rows)
    keep=[i for i,(_,t) in enumerate(coordinates) if t>=start]
    matrix=matrix[keep];coordinates=[coordinates[i] for i in keep]
    count,key=minimum(matrix)
    r,a,b=key
    codes=[int((c-r*x-a*y*y-b*y)%83) for c,y,x in matrix.tolist()]
    assert len(set(codes))==count
    return dict(minimum=count,key=key,support=sorted(set(codes)),coordinates=coordinates)

def main():
    records=[json.loads((HERE/p).read_bytes()) for p in ('result.json','framing.json')]
    plants=[]
    for start,record in zip((2,3),records,strict=True):
        for p in record['plants']:
            fit=solve(p['rows'],start)
            assert fit['minimum']==37 and list(fit['key'])==p['key']
            plants.append(dict(seed=p['seed'],start=start,fit=fit))
    source=core.ROOT/'data/corpus.json'
    rows=json.loads(source.read_bytes())['full']
    assert sum(map(len,rows.values()))==1036
    permutation=records[0]['control_permutation']
    control={p:[permutation[x] for x in row] for p,row in rows.items()}
    results=[]
    for start in (2,3):
        for name,data in [('actual',rows),('control',control)]:
            fit=solve(data,start)
            results.append(dict(start=start,dataset=name,fit=fit))
            print(start,name,fit['minimum'],fit['key'],flush=True)
    paths=[source,HERE/'run.py',HERE/'result.json',HERE/'framing.json',HERE/'MINIMUM_PLAN.md',Path(__file__)]
    output=dict(hashes={str(p.relative_to(core.ROOT)):core.digest(p) for p in paths},plants=plants,results=results)
    (HERE/'minimum.json').write_text(json.dumps(output,indent=2)+'\n')

if __name__=='__main__':
    main()
