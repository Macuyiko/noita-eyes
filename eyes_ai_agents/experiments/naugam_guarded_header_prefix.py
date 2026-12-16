"""Exact prefix swaps with full-trace individual-card suffix domains."""
from concurrent.futures import ProcessPoolExecutor
from hashlib import sha256
import json
from pathlib import Path
import random
from pysat.card import CardEnc
from pysat.solvers import Cadical195
from naugam_relative_cuts import plant,rotate,step,trie

root=Path(__file__).resolve().parents[1]
src=root/'data/corpus.json'
prior=Path(__file__).with_name('naugam_all_guarded_header_cuts.json')


def prefix_formula(rows,cuts,d,s,k,depth):
    n=83
    windows=[rotate((1<<k)-1,-c,n) for c in cuts]
    allbits=(1<<n)-1
    tree=trie(rows)
    unary={}
    needed={}
    def back(node,t):
        ds=[allbits]*n
        labels=set()
        for c,(ids,child) in node.items():
            h=allbits
            for i in ids:
                h &= windows[i]
            below,used=back(child,t+1)
            ds=[v&w for v,w in zip(ds,step(c,below,h,n,d,s))]
            if t<depth:
                labels.add(c)
                labels.update(used)
        if t<=depth:
            unary[id(node)]=ds
            needed[id(node)]=labels
        return ds,labels
    back(tree,0)
    cnf=[]
    top=0
    def amo(vs):
        nonlocal top
        if len(vs)>1:
            enc=CardEnc.atmost(vs,1,top_id=top)
            top=max(top,enc.nv)
            cnf.extend(enc.clauses)
    def variables(positions):
        nonlocal top
        vs={}
        for x in positions:
            top+=1
            vs[x]=top
        cnf.append(list(vs.values()))
        amo(list(vs.values()))
        return vs
    initial={c:variables(x for x in range(n) if unary[id(tree)][c]>>x&1) for c in range(n)}
    for x in range(n):
        amo([v[x] for v in initial.values() if x in v])
    def forward(node,old,t):
        if t==depth:
            return
        for c,(_,child) in node.items():
            actor=old[c]
            after={}
            for a in needed[id(child)]:
                options={}
                dest=set()
                for x,var in old[a].items():
                    passive=(x-d)%n
                    if a==c:
                        choices=[((),(x+d+s)%n)]
                    elif passive not in actor:
                        choices=[((),(x+s)%n)]
                    elif len(actor)==1:
                        choices=[((),(passive+s)%n)]
                    else:
                        hit=actor[passive]
                        choices=[((-hit,),(passive+s)%n),((hit,),(x+s)%n)]
                    options[var]=choices
                    dest.update(z for _,z in choices if unary[id(child)][a]>>z&1)
                vs=variables(sorted(dest))
                for var,choices in options.items():
                    for guard,z in choices:
                        cnf.append([-var,*guard,*([vs[z]] if z in vs else [])])
                after[a]=vs
            forward(child,after,t+1)
    forward(tree,initial,0)
    return cnf,initial


def solve(rows,cuts,d,s,k,depth,key=None):
    cnf,ids=prefix_formula(rows,cuts,d,s,k,depth)
    with Cadical195(bootstrap_with=cnf) as solver:
        solver.conf_budget(18000)
        given=[] if key is None else [ids[c][key.index(c)] for c in range(83)]
        ok=solver.solve_limited(assumptions=given)
        result=dict(status={True:'SAT',False:'UNSAT',None:'UNKNOWN'}[ok],
                    clauses=len(cnf),conflicts=solver.accum_stats()['conflicts'])
        if ok:
            model=set(solver.get_model())
            positions=[next(x for x,v in xs.items() if v in model) for xs in ids.values()]
            initial=sorted(range(83),key=positions.__getitem__)
            limits=[]
            for row,cut in zip(rows,cuts):
                deck=initial.copy()
                passed=0
                for c in row:
                    x=deck.index(c)
                    if (x+cut)%83>=k:break
                    y=(x+d)%83
                    deck[x],deck[y]=deck[y],deck[x]
                    deck=deck[-s:]+deck[:-s] if s else deck
                    passed+=1
                assert passed>=min(depth,len(row))
                limits.append(passed)
            result.update(positions=positions,replay=limits)
        return result


def run(case):
    k,d,a=case
    full=json.loads(src.read_bytes())['full']
    rows=[r[1:] for r in full.values()]
    headers=[r[0] for r in full.values()]
    cuts=[a*(h-headers[0])%83 for h in headers]
    return solve(rows,cuts,d,(k-d)%83,k,24)


if __name__=='__main__':
    full=json.loads(src.read_bytes())['full']
    headers=[r[0] for r in full.values()]
    checks=[]
    for d,s,k,a in ((33,8,41,25),(29,9,38,58)):
        cuts=[a*(h-headers[0])%83 for h in headers]
        rows,key=plant([r[1:] for r in full.values()],cuts,83,d,s,k,random.Random(1971000+d))
        check=solve(rows,cuts,d,s,k,24,key)
        assert check['status']=='SAT' and check['replay']==list(map(len,rows))
        checks.append(sha256(bytes(key)).hexdigest())
    old=json.loads(prior.read_bytes())['results']
    cases=[(int(k),d,int(a)) for k,slopes in old.items() for a,v in slopes.items() for d in v['open']]
    with ProcessPoolExecutor(max_workers=5) as pool:
        reports=dict(zip(('/'.join(map(str,c)) for c in cases),pool.map(run,cases)))
    print({v:sum(r['status']==v for r in reports.values()) for v in ('SAT','UNSAT','UNKNOWN')})
    paths=(src,prior,Path(__file__),Path(__file__).with_name('naugam_relative_cuts.py'))
    Path(__file__).with_suffix('.json').write_text(json.dumps(dict(results=reports,controls=checks,
        coordinates='All raw[1,end), prefix raw[1,25) receives complete physical swaps, individual necessary continuations on all panels. 18000 conflicts/case. Previously exposed.',
        hashes={p.name:sha256(p.read_bytes()).hexdigest() for p in paths}),indent=1))
