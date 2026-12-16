from flip_cuts import *
from pysat.solvers import Solver
from pysat.card import CardEnc
from pysat.formula import IDPool
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
def solve(rows,gap,width,e,cap,pin=None):
    pool=IDPool()
    with Solver(name='cadical195') as s:
        add=s.add_clause
        def amo(row):
            for cl in CardEnc.atmost(list(row),1,vpool=pool).clauses:add(cl)
        chart={}
        for sign in (-1,1):
            mat=[[pool.id() for _ in range(83)] for _ in range(83)]
            for r,row in enumerate(mat):
                amo(row);chart[sign,r]=row
            for col in zip(*mat):amo(col)
        seen={(d,r):[pool.id() for _ in range(83)] for d in (-1,1) for r in range(83)}
        axes=[pool.id() for _ in range(83)]
        add(axes[1:]);amo(axes);add([-axes[0]])
        # One rank per card per track. rank+ = rank- + axis.
        for d in (-1,1):
            for r in range(83):add(chart[d,r])
        for r in range(83):
            for j in range(1,83):
                a=chart[1,(r+j)%83];b=chart[-1,r]
                for x,y in zip(a,b):add([-y,-axes[j],x])
        flags={}
        for k,row in rows.items():
            f=[pool.id() for c in row]
            for i,z in enumerate(f):
                flags[k,i]=z
                if pin is not None:add([z if i in pin[k] else -z])
                for v in f[i+1:i+gap]:add([-z,-v])
                if i+width<=len(f):add(f[i:i+width])
            # (direction,coordinate) before each cell. Trigger reverses, no motion.
            cur={(1,0):pool.id()};add(list(cur.values()))
            for i,c in enumerate(row):
                nxt={}
                for (d,r),v in cur.items():
                    add([-v,-f[i],chart[d,r][c]])
                    add([-v,f[i],-chart[d,r][c]])
                    add([-v,seen[d,r][c]])
                    add([-v,f[i],-seen[d,(r+d)%83][c]])
                    add([-v,-chart[-d,r][c]])
                    for target,lit in [((d,(r+d)%83),f[i]),((-d,r),-f[i])]:
                        if target not in nxt:nxt[target]=pool.id()
                        add([-v,lit,nxt[target]])
                cur=nxt
        for a,b in e.values():
            x,y=flags[a],flags[b]
            add([-x,y]);add([x,-y])
        s.conf_budget(cap)
        answer=s.solve_limited()
        result=dict(answer=answer,stats=s.accum_stats(),variables=s.nof_vars())
        if answer:
            chosen=set(s.get_model())
            result['events']={k:[i for i in range(len(row)) if flags[k,i] in chosen] for k,row in rows.items()}
            result['axis']=axes.index(next(x for x in axes if x in chosen))
            result['deck']=[next(c for c,x in enumerate(chart[1,r]) if x in chosen) for r in range(83)]
            audit(rows,result['events'],gap,width,e)
        return result
def audit(rows,ev,gap,width,e):
    seen={};rev={}
    for k,row in rows.items():
        events=ev[k]
        assert all(gap<=b-a<=width for a,b in zip(events,events[1:]))
        assert all(any(i<=x<i+width for x in events) for i in range(len(row)-width+1))
        if not events:continue
        pos=events[0]
        for j,t in enumerate(events):
            if j:pos+=(-1)**j*(t-events[j-1]-1)
            key=j%2,pos%83
            assert seen.setdefault(key,row[t])==row[t]
            assert rev.setdefault((j%2,row[t]),key)==key
    for (a,i),(b,j) in e.values():assert (i in ev[a])==(j in ev[b])
def run(case):
    g,b,t,cap=case
    res=solve(data,g,b,w if t else {},cap)
    print(case,res['answer'],res['stats'],flush=True)
    save('axis_%d_%d_%d'%(g,b,t),dict(case=case,solver=res))
def save(tag,res):
    P.with_name('flip_'+tag+'.json').write_text(json.dumps(dict(results=res,coordinates='raw zero-based header-inclusive common raw0',windows=WINDOWS,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in (P,CORPUS,P.with_name('flip_cuts.py'),P.with_name('rotation_lower.py'),P.with_name('paperclip_three_distances.py'))}),indent=1))
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:list(pool.map(run,[(g,12,t,150000) for g in (2,3) for t in (0,1)]))
