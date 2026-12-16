"""Eliminate unknown root positions using cycles, keeping segment-wide passive budgets."""
from collections import Counter,defaultdict
from itertools import accumulate
from ortools.sat.python import cp_model
from prepare import *
def construct(rows,specs):
    cuts=defaultdict(set)
    for a,s,b,t,l in specs:
        cuts[a].add(s);cuts[b].add(t)
    segments={a:list(zip([0]+sorted(v),sorted(v))) for a,v in cuts.items()}
    bounds={};adj=defaultdict(list);equations=[]
    for a,s,b,t,l in specs:
        for x,y in sorted(set(zip(rows[a][s:s+l],rows[b][t:t+l]))):
            expr=Counter()
            for panel,end,label,sign in [(a,s,x,-1),(b,t,y,1)]:
                for i,j in segments[panel]:
                    if j>end:break
                    var=(panel,i,j,label);part=rows[panel][i:j]
                    bounds[var]=min(len(set(part)-{label})+part.count(label),len(part)-part.count(label))
                    expr[var]+=sign
            expr['rotation']=s-t
            expr['active']=rows[a][:s].count(x)-rows[b][:t].count(y)
            adj[x].append((y,expr,1));adj[y].append((x,expr,-1))
            equations.append((x,y,expr))
    seen={}
    for v in sorted(adj):
        if v in seen:continue
        seen[v]=Counter();queue=[v]
        for x in queue:
            for y,e,sgn in adj[x]:
                if y in seen:continue
                val=seen[x].copy();val.update({k:sgn*c for k,c in e.items()})
                seen[y]=val;queue.append(y)
    cycles=[]
    for x,y,e in equations:
        z=seen[x].copy();z.update(e);z.subtract(seen[y]);z={k:v for k,v in z.items() if v}
        if z:cycles.append(z)
    return bounds,cycles,equations
def solve(rows,specs,sigma,seconds=3):
    bounds,cycles,eq=construct(rows,specs)
    model=cp_model.CpModel();variables={}
    relevant=set().union(*(set(z) for z in cycles))
    for k,cap in bounds.items():
        if k in relevant:variables[k]=model.new_int_var(0,cap,str(k))
    groups=defaultdict(list)
    for (a,i,j,x),v in variables.items():groups[a,i,j].append(v)
    for (a,i,j),vs in groups.items():model.add(sum(vs)<=j-i)
    for z in cycles:
        rhs=(z.get('active',0)+sigma*z.get('rotation',0))%83
        terms=[(c,variables[k],bounds[k]) for k,c in z.items() if k in variables]
        limit=(sum(abs(c)*cap for c,_,cap in terms)+165)//83
        wrap=model.new_int_var(-limit,limit,'wrap')
        model.add(rhs+sum(c*v for c,v,_ in terms)==83*wrap)
    solver=cp_model.CpSolver();solver.parameters.max_time_in_seconds=seconds
    solver.parameters.num_search_workers=4
    status=solver.solve(model)
    out=dict(status=solver.status_name(status),sigma=sigma,cycles=len(cycles))
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        hits={k:solver.value(v) for k,v in variables.items() if solver.value(v)}
        out['hits']=[[*k,v] for k,v in sorted(hits.items())]
    return out
if __name__=='__main__':
    rows=list(load_corpus().values())
    out={n:[solve(rows,spec[:k],s) for s in range(83)] for n,k in [('pair',2),('three',3)]}
    (HERE/'cycles.json').write_text(json.dumps(out))
    for n,r in out.items():print(n,Counter(v['status'] for v in r))

