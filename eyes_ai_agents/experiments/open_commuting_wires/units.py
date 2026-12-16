from integer import *
from heapq import heapify,heappush,heappop
def solve_units(ms,r):
    root,tree,eq=eqs(ms)
    positions={};rows=[];origins=[];ops=[]
    def reduce(x):
        trace={}
        todo=[positions[t] for t in x if t in positions]
        heapify(todo)
        while todo:
            p=heappop(todo)
            t,row=rows[p]
            if t not in x:continue
            coeff=-x[t]*row[t]
            for v in row:
                if v not in x and v in positions:heappush(todo,positions[v])
            addscaled(x,row,coeff);trace[p]=coeff
        return trace
    def recover(trace):
        # Each pivot row = its raw loop plus a combination of earlier rows.
        usage={p:-c for p,c in trace.items()}
        cert=[]
        for p in reversed(range(len(rows))):
            c=usage.get(p,0)
            if c:
                raw,prior=origins[p];cert.append([*ops[raw],c])
                addscaled(usage,prior,c)
        return cert
    for delta in sorted(product(range(-r,r+1),repeat=3),key=lambda d:(sum(map(abs,d)),d)):
        for edge,e in eq:
            i=len(ops);ops.append((edge,delta))
            x=translated(e,delta);trace=reduce(x)
            unit=[v for v,c in x.items() if abs(c)==1]
            if unit:
                t=max(unit,key=lambda v:(sum(abs(y) for y in v[1:]),v))
                positions[t]=len(rows)
                rows.append((t,x));origins.append((i,trace))
        goal=[]
        for j in range(3):
            x={(j,0,0,0):1};trace=reduce(x)
            goal.append(None if x else trace)
        if all(v is not None for v in goal):
            return dict(root=root,tree=tree,probes=len(ops),certificates=[recover(v) for v in goal])
if __name__=='__main__':
    m=getmaps()
    for r in [2,3]:
        cert=solve_units(m,r)
        print(r,[len(v) for v in cert['certificates']] if cert else None,flush=True)
        if cert:
            (HERE/'integer.json').write_text(json.dumps(cert));break
