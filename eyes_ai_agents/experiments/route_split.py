import route_extend as ex
from pathlib import Path
import itertools,json,hashlib
P=Path(__file__)
def run(mask):
    def split(rows,d):
        f,card=ex.strengthen(rows,d)
        for h,v in zip((0,1,82),mask):f.append([h+1 if v else -1-h])
        return f,card
    ex.base.wt.build=split
    e=ex.base.run((0,1,False));print(mask,e['status'],flush=True)
    return dict(mask=mask,result=e)
if __name__=='__main__':
    masks=[m for m in itertools.product([0,1],repeat=3) if not (m[0] and m[2])]
    with ex.base.ProcessPoolExecutor(6) as pool:out=list(pool.map(run,masks))
    F=ex.q.with_suffix('.json')
    hashes=json.loads(F.read_bytes())['hashes']
    for f in [F,P]:hashes[f.name]=hashlib.sha256(f.read_bytes()).hexdigest()
    P.with_suffix('.json').write_text(json.dumps(dict(hashes=hashes,cap=260000,results=out,coordinates='raw start 0 to end, d1, H[0,1,82]'))+'\n')
