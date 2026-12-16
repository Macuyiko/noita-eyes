"""Three equal-input copies: two of their normalized card trajectories coincide."""
from itertools import combinations
import hashlib,json,random
from pathlib import Path
from ortools.sat.python import cp_model
from paperclip_lock_steps import CORPUS

SITES={'Wa':('W1',32),'Ea':('E2',37),'Wb':('W1',62),'Eb':('E2',72)}
def solve(rows,names,log):
    # First two copies are the hypothesized locked pair. The third may merge.
    a,b,c=[rows[n][1:] for n in names]
    m=cp_model.CpModel()
    cards=sorted(set(a+b+c))
    r={v:m.new_int_var(0,82,'rank') for v in cards}
    m.add_all_different(list(r.values()));m.add(r[cards[0]]==0)
    d=m.new_int_var(0,41,'locked-offset')
    f=m.new_int_var(0,82,'third-offset')
    for x,y in set(zip(a,b)):
        m.add(r[y]-r[x]+83*m.new_bool_var('wrap')==d)
    signs={}
    prev=None
    for t,(x,z) in enumerate(zip(a,c)):
        if (x,z) not in signs:
            err=m.new_int_var(-1,1,'error')
            m.add(err==r[z]-r[x]-f+83*m.new_int_var(-1,1,'wrap'))
            ss=[m.new_bool_var('sign') for _ in range(3)]
            m.add_exactly_one(ss)
            for i,v in enumerate(ss):m.add(err==i-1).only_enforce_if(v)
            signs[x,z]=ss
        ss=signs[x,z]
        if prev is not None:
            m.add_implication(prev[1],ss[1])
            for i in (0,2):
                disp=i-1
                dom=cp_model.Domain.from_values([v for v in (disp,disp-83,disp+83) if abs(v)<=82])
                m.add_linear_expression_in_domain(r[x]-r[a[t-1]],dom).only_enforce_if([prev[i],ss[2-i]])
        prev=ss
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=10
    solver.parameters.num_search_workers=16
    solver.parameters.log_to_stdout=False;solver.parameters.log_search_progress=True
    solver.log_callback=lambda msg:log.write(msg+'\n')
    st=solver.solve(m)
    out=dict(status=solver.status_name(st),seconds=solver.wall_time,branches=solver.num_branches,conflicts=solver.num_conflicts)
    if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        rs={k:solver.value(v) for k,v in r.items()}
        free=iter(sorted(set(range(83))-set(rs.values())))
        ranks=[rs[x] if x in rs else next(free) for x in range(83)]
        offsets=[0,solver.value(d),solver.value(f)]
        assert all((ranks[y]-ranks[x])%83==offsets[1] for x,y in zip(a,b))
        out.update(ranks=ranks,offsets=offsets,replay=complete(rows,names,ranks,offsets))
    return out

def complete(rows,names,ranks,offsets):
    # For this rank witness and entry differences, all 83 origins at each time.
    choices=[]
    for t in range(1,len(rows[names[0]])):
        opts={}
        for o in range(83):
            hs=[]
            for n,p in zip(names,offsets):
                prev,c=rows[n][t-1:t+1]
                cur=(ranks[c]-p-o)%83
                hs.append(cur-int((ranks[prev]-p-o)%83<cur))
            if len(set(hs))==1:opts[o]=hs[0]
        if not opts:return dict(status='no origin',offset=t-1)
        choices.append(opts)
    # First try all constant rotations. Otherwise use bounded backtracking for
    # a deterministic table of up to five rotations, with free incoming phases.
    def certify(origins,table):
        ring=sorted(range(83),key=ranks.__getitem__)
        heads=[opts[o] for opts,o in zip(choices,origins)]
        for n,off in zip(names,offsets):
            o=(origins[0]+off)%83
            for t,h in enumerate(heads,1):
                vis=ring[o:]+ring[:o];vis.remove(rows[n][t-1])
                assert vis[h]==rows[n][t]
                if t<len(heads):o=(o+table[h])%83
        return dict(status='physical witness',origins=origins,heads=heads,table=table)
    for o in choices[0]:
        for s in range(83):
            os=[(o+i*s)%83 for i in range(len(choices))]
            if all(p in opts for p,opts in zip(os,choices)):
                return certify(os,{opts[p]:s for p,opts in zip(os,choices)})
    nodes=0
    def dfs(os,table,steps):
        nonlocal nodes
        nodes+=1
        if nodes>80000:return
        i=len(os)-1
        if i==len(choices)-1:return certify(os,table)
        o=os[-1];h=choices[i][o]
        if h in table:
            s=table[h];p=(o+s)%83
            if p in choices[i+1]:return dfs(os+[p],table,steps)
        else:
            for p in sorted(choices[i+1],key=lambda p:(p-o)%83 not in steps):
                s=(p-o)%83
                if s not in steps and len(steps)>=5:continue
                ans=dfs(os+[p],table|{h:s},steps|{s})
                if ans or nodes>80000:return ans
    for o in choices[0]:
        result=dfs([o],{},set())
        if result:return result
        if nodes>80000:break
    return dict(status='node cap' if nodes>80000 else 'no five-rotation completion for fixed ranks',nodes=nodes)

def main():
    data=json.loads(CORPUS.read_bytes())['full']
    rows={k:data[a][i-1:i+25] for k,(a,i) in SITES.items()}
    rng=random.Random(2075)
    ring=rng.sample(range(83),83);offsets=[0,15,37]
    plant={k:[ring[(p+h)%83]] for k,p,h in zip('abc',offsets,(3,6,40))}
    heads=[15]+[rng.randrange(82) for _ in range(24)]
    table=[rng.choice([0,5,12,22,32]) for _ in range(82)]
    for k,o in zip('abc',offsets):
        for h in heads:
            v=ring[o:]+ring[:o];v.remove(plant[k][-1]);plant[k].append(v[h])
            o=(o+table[h])%83
    assert complete(plant,'abc',[ring.index(i) for i in range(83)],offsets)['status']=='physical witness'
    path=Path(__file__);out={}
    with path.with_suffix('.log').open('w',encoding='utf8') as log:
        for triple in [('a','b','c')]+list(combinations(SITES,3)):
            pr=plant if triple[0]=='a' else rows
            for i,j in combinations(range(3),2):
                names=[triple[i],triple[j],triple[3-i-j]]
                key='/'.join(names);log.write('\nTEST '+key+'\n')
                out[key]=solve(pr,names,log)
                print(key,out[key]['status'],out[key].get('replay',{}).get('status'),flush=True)
    path.with_suffix('.json').write_text(json.dumps(dict(results=out,sites=SITES,seed=2075,coordinates='raw zero-based header-inclusive',hashes={v.name:hashlib.sha256(v.read_bytes()).hexdigest() for v in (path,CORPUS,path.with_name('paperclip_lock_steps.py'))}),indent=1))

if __name__=='__main__':main()
