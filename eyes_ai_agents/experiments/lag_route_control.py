import lag_dense_verify as audit
from lag_cube import *
from hashlib import sha256
src=Path(__file__)
def run(h,seed):
    def build(control):
        sol,H=encode(control=control)
        for i in range(83):sol.add_clause([H[i],H[i-1],H[i-2]])
        for i in h[:11]:sol.add_clause([H[i]])
        return sol,H
    audit.encode=build
    audit.controls(h,seed)
if __name__=='__main__':
    cases=[]
    for g,s in json.loads(src.with_name('lag_cube.json').read_bytes()):
        if s!='False' and len(cases)>=2:continue
        if s!='False' and len(cases)==1 and g[0]==2:continue
        tail=83-sum(g)
        h=head(g+[2]*((tail-2)//2))
        seed=22400+len(cases)
        run(h,seed)
        cases.append((seed,h))
    print(len(cases))
    paths=[src,Path(audit.__file__),src.with_name('lag_route.json')]
    src.with_suffix('.json').write_text(json.dumps(dict(pinned=cases,hashes={v.name:sha256(v.read_bytes()).hexdigest()for v in paths})))
