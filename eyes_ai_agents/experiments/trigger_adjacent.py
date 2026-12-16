"""Positive reachability SAT for a single +2 input on a guarded wheel."""
from pathlib import Path
import random,json,time,subprocess,tempfile
from hashlib import sha256
from pysat.solvers import Solver
from pysat.formula import IDPool
from pysat.card import CardEnc
from private_ring_support import CORPUS,ties
from concurrent.futures import ProcessPoolExecutor
N=83
def solve(args,certify=False):
    data,edges,gap,maximum,cap,extra,solver=args
    start=time.monotonic()
    pool=IDPool()
    r=[[pool.id() for _ in range(N)] for c in range(N)]
    use=[pool.id() for _ in range(N)]
    tied={p for e in edges for p in e}
    with Solver(name=solver,with_proof=certify) as sat, tempfile.TemporaryDirectory() as tmp:
        if certify:
            body=Path(tmp)/'body'
            stream=body.open('w',newline='\n')
            count=0
            def add(cl):
                nonlocal count
                count+=1
                stream.write(' '.join(map(str,cl))+' 0\n')
                sat.add_clause(cl)
        else:add=sat.add_clause
        def amo(row):
            for clause in CardEnc.atmost(list(row),1,vpool=pool).clauses:add(clause)
        for row in r:
            add(row);amo(row)
        for col in zip(*r):amo(col)
        add([use[0]]);add([-use[2]])
        for i in range(1,N):add([-use[i],-use[(i+1)%N]])
        t={};states={};h={};read={};paths={}
        for k,row in data.items():
            hist=[]
            path=()
            prev=None
            for i,c in enumerate(row[1:],1):
                path+=(c,)
                if path in paths:
                    z,cur=paths[path]
                else:
                    z=pool.id()
                    cur={n:pool.id() for n in range((i-1)//maximum,(i-2+gap)//gap+1)}
                    paths[path]=(z,cur)
                    add(list(cur.values()));amo(cur.values())
                    for b in hist[-(gap-1):]:add([-b,-z])
                    if i>=maximum:add(hist[-(maximum-1):]+[z])
                    if prev:
                        p=hist[-1]
                        for n,v in prev.items():
                            for bit in (0,1):
                                add([-v,-p if bit else p]+([cur[n+bit]] if n+bit in cur else []))
                        for n,v in cur.items():
                            for bit in (0,1):
                                add([-v,-p if bit else p]+([prev[n-bit]] if n-bit in prev else []))
                t[k,i]=z;states[k,i]=cur
                hist.append(z);prev=cur
                if (k,i) in tied:
                    h[k,i]=[pool.id() for _ in range(N)]
                    amo(h[k,i])
                for n,v in cur.items():
                    s=(i-1+n)%N
                    add([-v,-z,r[c][s]])
                    add([-v,z,-r[c][s]])
                    if (c,s) not in read:
                        a=read[c,s]=pool.id()
                        for head in range(N):
                            add([-a,-r[c][(s+head)%N],use[head]])
                    add([-v,read[c,s]])
                    if (k,i) in tied:
                        for head in range(N):
                            add([-v,-r[c][(s+head)%N],h[k,i][head]])
        # If both phases s and s+1 can emit c, then the latter must be
        # the special head. Otherwise that ordinary head would repeat c.
        for (c,s),a in read.items():
            b=read.get((c,(s+1)%N))
            if b:add([-a,-b,r[c][(s+1)%N]])
        for a,b in edges:
            for v,w in zip([t[a]]+h[a],[t[b]]+h[b]):
                add([-v,w]);add([v,-w])
        if extra:
            assert maximum==12 and gap in (2,3)
            for i in (68,84,90):
                for a,v in states['E4',i].items():
                    add([-v]+[w for b,w in states['W4',i].items() if b-a>=5+gap])
                for b,w in states['W4',i].items():
                    add([-w]+[v for a,v in states['E4',i].items() if b-a>=5+gap])
        sat.conf_budget(cap)
        ok=sat.solve_limited()
        res=dict(gap=gap,maximum=maximum,cap=cap,extra=extra,solver=solver,status=str(ok),stats=sat.accum_stats(),seconds=time.monotonic()-start)
        if certify:
            stream.close()
            if ok is False:
                tool=Path(tempfile.gettempdir())/'eyes1465-drat.exe'
                assert sha256(tool.read_bytes()).hexdigest()=='6345fcfd6477063d742c2d5998f556856ffb5a28a3370446872ff86a16f67918'
                cnf,proof=[Path(tmp)/x for x in ('wheel.cnf','wheel.drat')]
                cnf.write_bytes(f'p cnf {pool.top} {count}\n'.encode()+body.read_bytes())
                proof.write_text('\n'.join(sat.get_proof())+'\n',newline='\n')
                print('Checking',gap,cnf.stat().st_size,proof.stat().st_size,flush=True)
                check=subprocess.run([str(tool),str(cnf),str(proof)],capture_output=True,timeout=240)
                assert check.returncode==0 and b'VERIFIED' in check.stdout,check.stdout[-800:]
                res['verified']={p.name:sha256(p.read_bytes()).hexdigest() for p in (cnf,proof,tool)}
        if ok:
            truth=set(sat.get_model())
            ranks=[next(i for i,v in enumerate(row) if v in truth) for row in r]
            assert sorted(ranks)==list(range(N))
            heads={}
            for k,row in data.items():
                pos=0;flags=[]
                for i,c in enumerate(row[1:],1):
                    head=heads[k,i]=(ranks[c]-pos)%N
                    flags.append(int(head==0))
                    pos+=1+flags[-1]
                    assert flags[-1]==(t[k,i] in truth)
                    assert sum(flags[-gap:])<=1 and (i<maximum or sum(flags[-maximum:])>0)
            used=set(heads.values())|{0}
            assert all((u+1+(u==0))%N not in used for u in used)
            assert all(heads[a]==heads[b] for a,b in edges)
            res.update(ranks=ranks,support=len(used))
        print({k:v for k,v in res.items() if k!='ranks'},flush=True)
        return res
def main():
    data=json.loads(CORPUS.read_bytes())['full']
    e=sum(ties(data).values(),[])
    assert len(e)==60
    rng=random.Random(2090)
    deck=rng.sample(range(83),83)
    sample={};eq=[]
    for k,row in data.items():
        pos=0
        sample[k]=[0]
        rep={}
        for i in range(1,43):
            u=0 if i%6==0 else rng.choice([1,3,5,7,9,11,13])
            if u in rep:eq.append(((k,rep[u]),(k,i)))
            rep[u]=i
            sample[k].append(deck[(pos+u)%83])
            pos+=1+(u==0)
    control=solve((sample,eq,3,12,100000,False,'cadical195'))
    assert control['status']=='True'
    with ProcessPoolExecutor(2) as ex:
        jobs=[ex.submit(solve,(data,[],3,12,250000,False,'cadical195')),
              ex.submit(solve,(data,e,2,12,400000,True,'cadical195'))]
        p=Path(__file__)
        for i,j in enumerate(jobs):
            res=j.result()
            files=[p,CORPUS,p.with_name('trigger_reachable.json')]
            p.with_name(f'trigger_adjacent_{i}.json').write_text(json.dumps(dict(seed=2090,coordinates='raw zero-based header-inclusive common raw1',ties=60*i,control=control,result=res,hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
if __name__=='__main__':main()
