"""Three linked card groups on one wheel with free panel starts, all corpus reads of these groups."""
from pathlib import Path
from hashlib import sha256
import json
from private_ring_support import CORPUS,ties,components,rotate,bits,masks

def evaluate(data,blocks,limit):
    groups=sorted(blocks,key=lambda b:-len(b))[:3]
    occ=[bits(v%83 for v in b.values()) for b in groups]
    assert all(o.bit_count()==len(b) for o,b in zip(occ,groups))
    gs=[masks(data,b) for b in groups]
    moved=[[{k:rotate(m,s) for k,m in g.items()} for s in range(83)] for g in gs]
    pairs=[]
    for i in range(83):
        a=occ[0]|rotate(occ[1],i)
        if a.bit_count()<len(groups[0])+len(groups[1]):continue
        for j in range(83):
            if a&rotate(occ[2],j):continue
            u={k:gs[0][k]|moved[1][i][k]|moved[2][j][k] for k in data}
            pairs.append((i,j,u))
    return pairs

def check(data,pairs,x,y,cap):
    best=cap+1;w=None
    for i,j,u in pairs:
        left=u['W1']|rotate(u['E2'],-x)
        right=u['E4']|rotate(u['W4'],-y)
        if max(left.bit_count(),right.bit_count())>=best:continue
        for z in range(83):
            union=left|rotate(right,-z)
            n=union.bit_count()
            if n>=best:continue
            for k in ('E3','W3','E5','E1','W2'):
                n=max(n,min((union|rotate(u[k],v)).bit_count() for v in range(83)))
                if n>=best:break
            if n<best:best=n;w=(i,j,z)
    return best,w

def main():
    data=json.loads(CORPUS.read_bytes())['full'];edges=ties(data)
    p=Path(__file__);prior=p.with_name('private_ring_support.json')
    bounds=json.loads(prior.read_bytes())['bounds']
    best=84;out={}
    for x,y in sorted(set((x,y) for x,y,z,n in bounds)):
        phase={'W1':0,'E2':x,'E4':0,'W4':y}
        blocks=[pos for pos,lens in components({(data[k][t],data[j][u],u-t+phase[j]-phase[k]) for es in edges.values() for (k,t),(j,u) in es})]
        pairs=evaluate(data,blocks,best)
        score,w=check(data,pairs,x,y,best-1)
        out[y]=dict(x=x,placements=len(pairs),lower=score,improvement=w)
        if w:best=score;print(y,best,flush=True)
    p.with_suffix('.json').write_text(json.dumps(dict(results=out,lower=best,coordinates='raw zero-based header-inclusive, private raw1 phases',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (p,CORPUS,prior,p.with_name('private_ring_support.py'))}),indent=1))

if __name__=='__main__':main()
