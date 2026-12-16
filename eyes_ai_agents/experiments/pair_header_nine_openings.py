"""Common nine-panel body commands after independent headers from the same deck."""
import json,random
from pathlib import Path
from hashlib import sha256
from itertools import combinations
import z3

N=18
def bv(x):return z3.BitVecVal(x,N)
def bitmask(i):return 1<<i
def power2(x):return z3.And(x!=0,x&(x-1)==0)
def new(name):return z3.BitVec(name,N)


def solve(p,n,timeout,omit=()):
    s=z3.SolverFor('QF_BV')
    s.set(timeout=timeout)
    used=sorted({x for row in p.values() for x in row[:n+1]})
    chart={x:new(f'c{x}') for x in used}
    for x in chart.values():
        lo=x&8191
        s.add(z3.Or(z3.And(x==lo,power2(lo & (lo-1))),z3.And(lo==0,power2(x))))
    s.add(z3.Distinct(list(chart.values())))
    base=[new(f'g{i}') for i in range(n)]
    # Ghost trajectory on an unheaded identity deck. Enumerate the shared
    # command by selecting positions in increasing order and advancing the deck.
    ghost=[bv(1<<i) for i in range(13)]
    for i,x in enumerate(base):
        a,b=new(f'sa{i}'),new(f'sb{i}')
        aux=x&8191==0
        s.add(z3.Or(aux,z3.And(power2(a),power2(b),z3.ULT(a,b),a&0x3e001==0,b&0x3e001==0)))
        left=bv(0);right=bv(0)
        for k in range(1,13):
            left=left|z3.If(a==1<<k,ghost[k],bv(0))
            right=right|z3.If(b==1<<k,ghost[k],bv(0))
        s.add(z3.Implies(z3.Not(aux),x==left|right))
        if i+1<n:
            ghost=[z3.If(aux,ghost[0],left)]+[z3.If(aux,ghost[k],z3.If(a==1<<k,right,z3.If(b==1<<k,ghost[0],ghost[k]))) for k in range(1,13)]
    for j,row in enumerate(p.values()):
        hdr=chart[row[0]];a,b=new(f'a{j}'),new(f'b{j}')
        aux=hdr&8191==0
        s.add(z3.If(aux,z3.And(a==0,b==0),z3.And(power2(a),power2(b),z3.ULT(a,b),hdr==a|b,hdr&1==0)))
        for i,(x,label) in enumerate(zip(base,row[1:])):
            image=(x & ~(a|b|1))|z3.If(x&1!=0,a,bv(0))|z3.If(x&a!=0,b,bv(0))|z3.If(x&b!=0,bv(1),bv(0))
            if j in omit and i==n-1:
                pivot=ghost[0]
                mapped=z3.If(pivot==1,a,z3.If(pivot==a,b,z3.If(pivot==b,bv(1),pivot)))
                s.add(chart[label]&z3.If(aux,pivot,mapped)==0)
            else:
                s.add(chart[label]==z3.If(aux,x,image))
    status=s.check()
    out={'status':str(status)}
    if status==z3.sat:
        m=s.model()
        partial={k:m.eval(v).as_long() for k,v in chart.items()}
        pool=[(1<<a)|(1<<b) for a,b in combinations(range(13),2)]+[1<<i for i in range(13,18)]
        rest=iter(sorted(set(pool)-set(partial.values())))
        full=[partial[k] if k in partial else next(rest) for k in range(83)]
        assert set(full)==set(pool)
        streams=[]
        for row in p.values():
            d=[1<<i for i in range(13)]
            commands=[]
            for c in row[:n+1]:
                v=full[c]
                if v>=8192:commands.append([-1,v])
                else:
                    a,b=[i for i,val in enumerate(d) if v&val]
                    assert a>0
                    commands.append([a,b])
                    d[0],d[a],d[b]=d[a],d[b],d[0]
            streams.append(commands)
        anchor=next(st for j,st in enumerate(streams) if j not in omit)
        assert all(st[1:-1]==anchor[1:-1] and (j in omit or st[-1]==anchor[-1]) for j,st in enumerate(streams))
        out.update(chart=full,headers=[st[0] for st in streams],body=anchor[1:],last=[st[-1] for st in streams])
    if status==z3.unknown:out['reason']=s.reason_unknown()
    return out


def plant():
    rng=random.Random(2035)
    heads=list(combinations(range(1,13),2))
    seq=rng.sample(heads,4)
    table=list(combinations(range(13),2));rng.shuffle(table)
    p={}
    for j,h in enumerate(rng.sample(heads,9)):
        d=list(range(13));out=[]
        for a,b in [h]+seq:
            out.append(table.index(tuple(sorted((d[a],d[b])))))
            d[0],d[a],d[b]=d[a],d[b],d[0]
        p[j]=out
    return p


if __name__=='__main__':
    src=Path('data/corpus.json')
    p=json.loads(src.read_bytes())['full']
    control=solve(plant(),4,30000)
    assert control['status']=='sat'
    results={}
    for n in [5,6,7,8,9]:
        results[n]=solve(p,n,15000)
        print(n,results[n]['status'],flush=True)
        if results[n]['status']=='unsat':break
    repairs={}
    for count in (1,2,3):
        for subset in combinations(range(9),count):
            key=",".join(list(p)[j] for j in subset)
            repairs[key]=solve(p,6,15000,subset)
        print(count,{v:sum(r["status"]==v for r in repairs.values()) for v in ("sat","unsat","unknown")},flush=True)
        if any(v["status"]=="sat" for v in repairs.values()):break
    out=dict(repairs=repairs,results=results,control=control,plant_seed=2035,coords='raw0 header, body raw1..n inclusive, common sorted pivot command per column, all nine, all exposed',hashes={str(f):sha256(f.read_bytes()).hexdigest() for f in (src,Path(__file__))})
    Path(__file__).with_suffix('.json').write_text(json.dumps(out,indent=1))
