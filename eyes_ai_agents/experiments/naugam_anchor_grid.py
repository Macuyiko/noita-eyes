import hashlib,json,multiprocessing
from pathlib import Path
from naugam_anchor_transport import HERE,calculate
SOURCE=HERE.parent/'data/corpus.json'
R=json.loads(SOURCE.read_bytes())['full']
H=[R['E4'][21:68],R['W4'][21:71]]
T=[R['E4'][68:],R['W4'][71:]]
O=R['E4'][1:21]
def control():
    for d in range(1,47):
        rows=[r[d:]+r[:d] for r in H]
        if all(all(x!=y for x,y in zip(O+h+t,(O+h+t)[1:])) for h,t in zip(rows,T)):
            return d,rows
    raise ValueError
SHIFT,CTRL=control()
def one(case):
    D,S=case
    result=[]
    for hist in (H,CTRL):
        fitted=calculate(hist,T,O,37,D,S,34)
        value=fitted['bound']
        fail=value is None or value>97
        free=calculate(hist,T,O,37,D,S,0)['bound'] if fail else None
        result.append(dict(bound=value,fail=fail,free=free if fail else 'implied pass',
                           anchor_only=fail and free is not None and free<=97))
    return dict(D=D,S=S,target=result[0],control=result[1])
if __name__=='__main__':
    cases=[(D,(guard-D)%83) for D in range(1,83) for guard in range(37,47)]
    with multiprocessing.Pool(8) as pool:
        results=pool.map(one,cases,chunksize=2)
    print(json.dumps(dict(results=results,control_shift=SHIFT,frame='as naugam_anchor_transport; only post-divergence pre-entry histories rotated, fixed real suffixes and opening',
        hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (SOURCE,Path(__file__),HERE/'naugam_anchor_transport.py')})))
