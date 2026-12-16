"""Distinct headers, independent events, symbolic one-hot read, no fixed tags or rank cuts."""
from pathlib import Path
import hashlib,json
from pysat.solvers import Cadical195
from pysat.formula import IDPool
from pysat.card import CardEnc
from functools import cache
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__);C=P.parents[1]/'data/corpus.json'
D=json.loads(C.read_bytes())['full']
F=P.with_name('route_front.json')
def run(job):
    d,t,plant,slot=job
    data=[r[:] for r in D.values()]
    if plant:
        sample=next(e for e in json.loads(F.read_bytes())['results'] if e['job']==[d,t,0,True])
        deck,read,flags=sample['key'];it=iter(flags)
        for k,row in enumerate(data):
            st=deck[:]
            for i in range(len(row)):
                b=next(it)
                if i==0:row[i]=st[17+3*k]
                if i>2:row[i]=st[17+3*((i+2*k)%20)]
                h=st.index(row[i]);assert h in read
                if b:st[0],st[d]=st[d],st[0]
                st=st[1:]+st[:1]
                assert st.index(row[i]) not in read
    assert len({r[0] for r in data})==9
    targets=[]
    pool=IDPool();new=pool.id;s=Cadical195();add=s.add_clause
    H=[new()for i in range(83)]
    root=[[new() for i in range(83)]for c in range(83)]
    for line in root+list(zip(*root)):
        add(list(line));s.append_formula(CardEnc.atmost(list(line),1,vpool=pool).clauses)
    if plant:
        for i,c in enumerate(deck):add([root[c][i]]);add([H[i] if i in read else -H[i]])
        it=iter(flags)
    nodes=[None]*83
    @cache
    def at(j,c):
        if j<83:return root[c][j]
        x,a,b=nodes[j];u=at(a,c);v=at(b,c);w=new()
        add([x,u,-w]);add([x,-u,w]);add([-x,v,-w]);add([-x,-v,w])
        return w
    states={():list(range(83))};bits={}
    for row in data:
        path=()
        for c in row:
            st=states[path];path+=(c,)
            if path not in states:
                x=bits[path]=new()
                obs=[at(j,c)for j in st];add(obs)
                if len(path)==t+1:targets.append(obs)
                for i,y in enumerate(obs):
                    add([-y,H[i]])
                    if i in (0,d):
                        add([-y,x,-H[i-1]]);add([-y,-x,-H[d-i-1]])
                    else:add([-y,-H[i-1]])
                z=st[:];z[0]=len(nodes);z[d]=len(nodes)+1
                nodes.extend([(x,st[0],st[d]),(x,st[d],st[0])])
                states[path]=z[1:]+z[:1]
            if plant:add([bits[path] if next(it) else -bits[path]])
    assert len(targets)==9 and len(bits)==1036
    for col in zip(*targets):add([-v for v in col])
    if slot<0:
        for j in [0,1,d,d+1]:add([-root[5][j]])
    else:add([root[5][slot]])
    s.conf_budget(140000);ans=s.solve_limited()
    if plant:assert ans
    out=dict(job=job,status=str(ans),prefixes=len(bits),stats=s.accum_stats())
    if plant:out['controlsha']=hashlib.sha256(json.dumps([deck,read,flags,data]).encode()).hexdigest()
    print(job,ans,len(bits),out['stats']['conflicts'],flush=True)
    s.delete();return out
if __name__=='__main__':
    with ProcessPoolExecutor(8) as pool:
        out=list(pool.map(run,[(d,2,p,i) for p in (True,False) for d in (7,9) for i in ([0] if p else [-1,0,1,d,d+1])]))
    P.with_suffix('.json').write_text(json.dumps(dict(hashes={f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in [P,C,F]},coordinates='raw start 0 all panels',results=out))+'\n')

