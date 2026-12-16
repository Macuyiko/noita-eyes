"""Audit shortcut clauses directly from modular rank equalities; no path formula."""
from private_ring_support import CORPUS,ties
from pathlib import Path
import json
from hashlib import sha256
import z3
def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=sum(ties(data).values(),[])
    assert len(e)==60
    out=[]
    for gap in [2,3]:
        s=z3.SolverFor('QF_LIA')
        s.set(timeout=20000)
        n={}
        for k in ['E4','W4','W1','E2']:
            row=data[k]
            for i in range(1,len(row)+1):
                n[k,i]=z3.Int(f'{k}_{i}')
                if i==1:s.add(n[k,i]==0)
                else:
                    d=n[k,i]-n[k,i-1]
                    s.add(d>=0,d<=1)
                if i>gap:s.add(n[k,i]-n[k,i-gap]<=1)
                if i>12:s.add(n[k,i]-n[k,i-12]>=1)
        for k,l in [('E4','W4'),('W1','E2')]:
            for i in range(1,min(len(data[k]),len(data[l]))):
                if data[k][i]!=data[l][i]:break
                s.add(n[k,i+1]==n[l,i+1])
        rank=[z3.Int(f'r{v}') for v in range(83)]
        for r in rank:s.add(r>=0,r<83)
        for (k,i),(l,j) in e:
            u=rank[data[k][i]]-i-n[k,i]
            v=rank[data[l][j]]-j-n[l,j]
            s.add((u-v)%83==0,n[k,i+1]-n[k,i]==n[l,j+1]-n[l,j])
        s.add(z3.Or(*[n['W4',i]-n['E4',i]<5+gap for i in [68,84,90]]))
        status=s.check()
        print(gap,status,flush=True)
        assert status==z3.unsat
        out.append([gap,str(status)])
    p=Path(__file__)
    p.with_suffix('.json').write_text(json.dumps(dict(bounds=out,coordinates='raw zero-based header-inclusive common raw1',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [p,CORPUS,p.with_name('trigger_verify_2_1.json')]}),indent=1))
if __name__=='__main__':main()
