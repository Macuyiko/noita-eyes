"""Common deck, optional adjacent swap, then left rotation. Lazy queue CNF."""
from aba_full import C,D,sha,sets
from pathlib import Path
from pysat.solvers import Cadical195
from pysat.card import CardEnc
from pysat.formula import IDPool
from concurrent.futures import ProcessPoolExecutor
from functools import cache
import json,random
P=Path(__file__)
def plant(start):
    rng=random.Random(2206+start)
    deck=rng.sample(range(83),83);H=rng.sample(range(83),37)
    tags=[rng.randrange(2) for _ in deck]
    g={(k,i):(k,i) for k,row in D.items() for i in range(start,len(row))}
    for a,b in sets['middle']:
        u,v=g[a],g[b]
        g={x:u if y==v else y for x,y in g.items()}
    codes={x:rng.choice(H) for x in sorted(set(g.values()))}
    assert set(codes.values())==set(H)
    rows={}
    for k,row in D.items():
        state=deck[:];rows[k]=[None]*start
        for i in range(start,len(row)):
            h=codes[g[k,i]];rows[k].append(state[h])
            if tags[h]:state[0],state[1]=state[1],state[0]
            state=state[1:]+state[:1]
    return rows,deck,tags
def run(job):
    start,policy,enc,K,pin=job
    rows,deck,tags=plant(start) if pin else (D,None,None)
    s=Cadical195();add=s.add_clause;p=IDPool();new=p.id
    def equal(x,y,*z):
        if x!=y:add([*z,x,-y]);add([*z,-x,y])
    def vec():return [new() for _ in range(83)]
    root=[vec() for _ in range(83)]
    for line in root+list(zip(*root)):
        add(list(line));s.append_formula(CardEnc.atmost(list(line),1,vpool=p).clauses)
    tag=vec();H=vec()
    s.append_formula(CardEnc.atmost(H,K,vpool=p,encoding=enc).clauses)
    if pin is True:
        for i,c in enumerate(deck):add([root[i][c]]);add([tag[i] if tags[i] else -tag[i]])
    nodes=[None]*83
    @cache
    def at(j,c):
        if j<83:return root[j][c]
        v,x,y=nodes[j];a=at(x,c);b=at(y,c)
        if a==b:return a
        z=new();equal(z,a,v);equal(z,b,-v);add([-z,a,b]);add([z,-a,-b])
        return z
    obs={};bits={};states={():list(range(83))};events={}
    for k,row in rows.items():
        pre=()
        for i in range(start,len(row)):
            st=states[pre];c=row[i];pre=pre+(c,)
            w=obs[k,i]=[at(j,c) for j in st]
            if pre not in states:
                v=events[pre]=new()
                add(w)
                for x,f,h in zip(w,tag,H):
                    add([-x,h]);equal(f,v,-x)
                j=len(nodes);nodes.extend([(v,st[1],st[0]),(v,st[0],st[1])])
                states[pre]=[j]+st[2:]+[j+1]
            bits[k,i]=events[pre]
    for a,b in sets[policy]:
        equal(bits[a],bits[b])
        for x,y in zip(obs[a],obs[b]):equal(x,y)
    s.conf_budget(180000);ans=s.solve_limited()
    out=dict(job=job,status=str(ans),stats=s.accum_stats())
    if ans:
        m=set(s.get_model());deck=[next(i for i,x in enumerate(r) if x in m) for r in root]
        tags=[int(x in m) for x in tag];assert sorted(deck)==list(range(83))
        reads={}
        for k,row in rows.items():
            state=deck[:]
            for i in range(start,len(row)):
                h=reads[k,i]=state.index(row[i])
                assert obs[k,i][h] in m and tags[h]==int(bits[k,i] in m)
                if tags[h]:state[0],state[1]=state[1],state[0]
                state=state[1:]+state[:1]
        assert all(reads[a]==reads[b] for a,b in sets[policy])
        assert len(set(reads.values()))<=K
        out.update(width=len(set(reads.values())),key=[deck,tags],keysha=sha(json.dumps([deck,tags]).encode()))
    s.delete();print(job,ans,out['stats'],flush=True)
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(8) as pool:
        controls=list(pool.map(run,[(a,'middle',e,k,True) for a in range(2) for e in [1,3] for k in (36,37)]))
        assert all(x['status']==str(x['job'][3]==37) for x in controls)
        results=list(pool.map(run,[(a,'middle',e,37,'blind') for a in range(2) for e in [1,3]]))
    files=[C,P,P.with_name('aba_queue.py')]+[P.with_name(n+'.py') for n in ('aba_full','aba_shift','swap_wire_class')]
    P.with_name('aba_queue_blind.json').write_text(json.dumps(dict(hashes={f.name:sha(f.read_bytes()) for f in files},coordinates='zero-based raw, start to end all nine',cap=180000,controls=controls,results=results))+'\n')

