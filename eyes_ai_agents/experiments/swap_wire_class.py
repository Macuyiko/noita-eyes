"""Free switches constrained only by equal reads and equal decisions at proposed ties."""
from pathlib import Path
import random,json,time
from hashlib import sha256
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
P=Path(__file__)
src=P.parent.parent/'data/corpus.json'
data=json.loads(src.read_bytes())['full']
windows={'H1':('E2',39,'E2',74,32),'H3':('E4',68,'W4',71,34),'H5':('W1',29,'E2',34,28),'W1S':('W1',33,'W1',63,33),'H6':('W1',60,'E2',70,27)}
def edges(weak):
    out=[]
    for name,(a,i,b,j,n) in windows.items():
        pairs=list(zip(data[a][i:i+n],data[b][j:j+n]))
        for t,xy in enumerate(pairs):
            if (pairs.count(xy)>1 if weak else name!='W1S' or t>0):out.append(((a,i+t),(b,j+t)))
    assert len(out)==(60 if weak else 153)
    return out
def physical(deck,steps,d,rows,e):
    read={}
    for k,path in steps.items():
        z=deck[:]
        for t,bit in enumerate(path):
            read[k,t]=z.index(rows[k][t])
            if bit:z[0],z[d]=z[d],z[0]
            z=z[1:]+z[:1]
    return all(read[a,i]==read[b,j] and steps[a][i]==steps[b][j] for (a,i),(b,j) in e)
def plant(d,e):
    rng=random.Random(2097+d)
    head={(k,i):(k,i) for k,row in data.items() for i in range(len(row))}
    for a,b in e:
        u,v=head[a],head[b]
        head={x:u if y==v else y for x,y in head.items()}
    codes={x:rng.randrange(37) for x in sorted(set(head.values()))}
    cls=[rng.randrange(2) for _ in range(37)]
    deck=rng.sample(range(83),83);rows={};steps={}
    for k,row in data.items():
        z=deck[:];rows[k]=[];steps[k]=[]
        for i in range(len(row)):
            h=codes[head[k,i]]
            rows[k].append(z[h]);steps[k].append(cls[h])
            if cls[h]:z[0],z[d]=z[d],z[0]
            z=z[1:]+z[:1]
    assert physical(deck,steps,d,rows,e)
    return deck,steps,rows
def solve(d,e,rows,cap,pin=None):
    n=83;pool=IDPool()
    def vec():return [pool.id() for _ in range(n)]
    root=[vec() for c in range(n)]
    sites={a for pair in e for a in pair}
    classes=vec()
    limits={k:max(j for a,j in sites if a==k)+1 for k in sorted({k for k,j in sites})}
    with Solver(name='cadical195') as sat:
        add=sat.add_clause
        for line in root+list(zip(*root)):
            add(list(line));sat.append_formula(CardEnc.atmost(list(line),1,vpool=pool).clauses)
        def eq(x,y,z=None):
            p=[] if z is None else [z]
            add(p+[x,-y]);add(p+[-x,y])
        switches={};reads={}
        paths={}
        for k,last in limits.items():
            track=sorted(set(rows[k][:last]))
            board={c:root[c][:] for c in track}
            for t in range(last):
                if (k,t) in sites:reads[k,t]=board[rows[k][t]][:]
                path=tuple(rows[k][:t+1])
                if path not in paths:paths[path]=pool.id()
                s=switches[k,t]=paths[path]
                for h,v in enumerate(board[rows[k][t]]):eq(s,classes[h],-v)
                for r in board.values():
                    x,y=pool.id(),pool.id()
                    eq(r[0],x,s);eq(r[d],y,s);eq(r[d],x,-s);eq(r[0],y,-s)
                    r[0]=x;r[d]=y;r.append(r.pop(0))
        for a,b in e:
            eq(switches[a],switches[b])
            for x,y in zip(reads[a],reads[b]):eq(x,y)
        if pin:
            for j,c in enumerate(pin[0]):add([root[c][j]])
            for (k,i),v in switches.items():add([v if pin[1][k][i] else -v])
        sat.conf_budget(cap)
        ok=sat.solve_limited()
        res=dict(status=str(ok),stats=sat.accum_stats())
        if ok:
            truth=set(sat.get_model())
            deck=[next(c for c in range(n) if root[c][i] in truth) for i in range(n)]
            steps={k:[int(switches[k,i] in truth) for i in range(last)] for k,last in limits.items()}
            assert physical(deck,steps,d,rows,e)
            cls=[int(v in truth) for v in classes]
            inputs={}
            for k,row in rows.items():
                z=deck[:];inputs[k]=[]
                for i,c in enumerate(row):
                    h=z.index(c);inputs[k].append(h)
                    if i<limits.get(k,0):assert cls[h]==steps[k][i]
                    if cls[h]:z[0],z[d]=z[d],z[0]
                    z=z[1:]+z[:1]
            assert all(inputs[k][i]==inputs[l][j] for (k,i),(l,j) in e)
            res.update(deck=deck,classes=cls,inputs=inputs)
        return res
def run(args):
    d,weak,cap=args
    e=edges(weak)
    deck,steps,test=plant(d,e)
    assert solve(d,e,test,1000,(deck,steps))['status']=='True'
    res=solve(d,e,data,cap)
    print(d,weak,res['status'],res['stats']['conflicts'],flush=True)
    return dict(d=d,weak=weak,cap=cap,result=res,plant_sha256=sha256(json.dumps([deck,steps,test]).encode()).hexdigest())
if __name__=='__main__':
    prior=P.with_name('swap_wire_1.json')
    ds=[r['d'] for r in json.loads(prior.read_bytes())['results'] if r['result']['status']!='False']
    with ProcessPoolExecutor(6) as ex:
        out=list(ex.map(run,[(d,True,100000) for d in ds]))
        print(Counter(r['result']['status'] for r in out),flush=True)
        P.with_suffix('.json').write_text(json.dumps(dict(results=out,seed=2097,windows=windows,coordinates='raw zero-based header-inclusive common raw0',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in [src,P,prior]}),indent=1))
