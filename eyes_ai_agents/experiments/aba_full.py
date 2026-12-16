from aba_shift import C,D,sha
from pathlib import Path
import itertools,json
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Cadical195
from pysat.card import CardEnc
from pysat.formula import IDPool
from swap_wire_class import edges,plant
P=Path(__file__)
old=edges(True)
pair=[(('W3',i),('E3',i+1)) for i in [26,28]]
bridge=[(('W1',44),('W1',74)),pair[0]]
allmid=[((a,i+x),(b,j+x))for x in [-3,0,2,10]for (a,i),(b,j) in itertools.combinations([('W2',21),('W3',26),('E3',27)],2)]
assert len(allmid)==12
sets={'bridge':bridge,'core':old+pair[:1],'middle':old+allmid}
def test(job):
    start,policy,det,K=job
    E=sets[policy];U=set(itertools.chain(*E))
    ends={k:max(i for l,i in U if l==k)+1 for k,i in U}
    ends={k:len(row)for k,row in D.items()}
    pool=IDPool();s=Cadical195();add=s.add_clause
    def one(opts):
        add(opts);s.append_formula(CardEnc.atmost(opts,1,vpool=pool).clauses)
    root=[[pool.id()for i in range(83)]for c in range(83)]
    for line in root+list(zip(*root)):one(list(line))
    tag=[pool.id()for _ in range(83)]
    H=[pool.id() for _ in range(83)]
    if K<83:s.append_formula(CardEnc.atmost(H,K,vpool=pool).clauses)
    M={};B={}
    def equal(x,y,z=[]):
        add(z+[x,-y]);add(z+[y,-x])
    for k in sorted(ends):
        labels=set(D[k][start:ends[k]]) if det else {D[k][i] for l,i in U if l==k}
        pos={c:root[c].copy()for c in sorted(labels)}
        for i in range(start,ends[k]):
            v=B[k,i]=pool.id()
            if det or (k,i) in U:
                M[k,i]=pos[D[k][i]].copy()
                if det:
                    for h,x in enumerate(M[k,i]):
                        equal(tag[h],v,[-x]);add([-x,H[h]])
            for row in pos.values():
                a,b=pool.id(),pool.id()
                equal(row[0],a,[v]);equal(row[1],b,[v]);equal(row[1],a,[-v]);equal(row[0],b,[-v])
                row[0],row[1]=a,b;row.append(row.pop(0))
    for u,v in E:
        equal(B[u],B[v])
        for x,y in zip(M[u],M[v]):equal(x,y)
    rec=[]
    def solve(n):
        gate=pool.id()
        for k,last in ends.items():
            for i in range(start,last-n):add([-gate]+[-B[k,j] for j in range(i,i+n+1)])
        s.conf_budget(60000)
        ans=s.solve_limited(assumptions=[gate]);rec.append([n,str(ans)])
        if ans:
            m=set(s.get_model())
            deck=[next(c for c,r in enumerate(root) if r[h] in m)for h in range(83)]
            flags=[int(x in m) for x in tag]
            steps={};read={}
            assert sorted(deck)==list(range(83))
            for k,row in D.items():
                state=deck.copy();steps[k]=[]
                for i in range(start,len(row)):
                    h=read[k,i]=state.index(row[i])
                    event=flags[h] if det else int(B.get((k,i),0) in m)
                    if i<ends.get(k,0):assert event==int(B[k,i] in m)
                    steps[k].append(event)
                    if event:state[0],state[1]=state[1],state[0]
                    state=state[1:]+state[:1]
            assert all(read[u]==read[v] and steps[u[0]][u[1]-start]==steps[v[0]][v[1]-start]for u,v in E)
            assert all('1'*(n+1) not in ''.join(map(str,steps[k][:j-start]))for k,j in ends.items())
            assert len(set(read.values()))<=K
            res=dict(width=len(set(read.values())),deck=deck,flags=flags if det else None,steps=steps)
        else:res=ans
        add([-gate])
        return res
    lo=-1;hi=max(ends.values())-start
    best=solve(hi)
    if best and K==83:
        while hi-lo>1:
            n=(lo+hi)//2;r=solve(n)
            if r is None:break
            if r:best=r;hi=n
            else:lo=n
    s.delete();print(job,rec,flush=True)
    return dict(job=job,ends=ends,tests=rec,key=best,keysha=sha(json.dumps(best).encode()))
if __name__=='__main__':
    jobs=[(s,'middle',True,k) for k in (83,37) for s in (0,1)]
    with ProcessPoolExecutor(4)as pool:r=list(pool.map(test,jobs))
    files=[C,P,P.with_name('aba_shift.py'),P.with_name('swap_wire_class.py')]
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={x.name:sha(x.read_bytes())for x in files},coordinates='all nine raw0/raw1 to end; caps over full panels',cap=60000,sets=sets,results=r))+'\n')
