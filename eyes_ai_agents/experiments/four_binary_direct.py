import four_binary_stutter as f
from four_binary_stutter import *
from concurrent.futures import ProcessPoolExecutor
import time,random
P=Path(__file__)
def run(case):
    extra,shared,seed=case
    ev={26,30}|({33} if extra else set())
    ties={31,32} if shared else set()
    rows=data
    if seed:
        rng=random.Random(seed)
        z0=rng.sample(range(83),83);q=rng.sample(range(83),83)
        while q.index(0) in H:rng.shuffle(q)
        rows={}
        for k in ('E1','W1','E2'):
            z=z0;rows[k]=[0]*25
            for t in range(25,34 if k=='E1' else len(data[k])):
                h=heads[k,t] if k!='E1' else 0 if t in ev else heads['W1',t] if t in ties else rng.choice(sorted(H-{0}))
                rows[k].append(z[h])
                z=z[1:]+z[:1] if h else [z[i] for i in q]
    f.propagate_m=lambda d,e:(d,e)
    d,ed=f.partial(rows,heads,ties,ev,34)
    # H allows five extras, only 10 and 11 conflict. Split these if needed.
    out=dict(case=case,nodes=0,depth=0)
    start=time.monotonic()
    def dfs(d,depth):
        out['nodes']+=1;out['depth']=max(depth,out['depth'])
        if time.monotonic()-start>90:raise TimeoutError
        if not propagate_m(d,ed):return
        best=84
        for a in (d,d.transpose(0,2,1)):
            n=a.sum(axis=2);n[n<2]=100
            s,i=np.unravel_index(n.argmin(),n.shape)
            if n[s,i]<best:
                best=n[s,i];row=a[s,i]
        if best==84:
            z0=d[0].argmax(axis=1).argsort().tolist();q=d[-1].argmax(axis=1).tolist()
            hs=[]
            for k in ('E1','W1','E2'):
                z=z0
                for t in range(25,34 if k=='E1' else len(rows[k])):
                    h=z.index(rows[k][t])
                    if k=='E1':
                        hs.append(h);assert (h==0)==(t in ev)
                        if t in ties:assert h==heads['W1',t]
                    else:assert h==heads[k,t]
                    z=z[1:]+z[:1] if h else [z[i] for i in q]
                if k=='E1':after=z
            used=H|set(hs)
            if any((h-1 if h else q.index(0)) in used for h in used):return
            assert len(used)<=37
            out.update(deck=z0,perm=q,inputs=hs)
            for t in range(34,len(rows['E1'])):
                h=after.index(rows['E1'][t])
                if not legal(h,used) or h==q.index(0):
                    out['fail']=[t,rows['E1'][t],h];break
                used.add(h);after=after[1:]+after[:1] if h else [after[i] for i in q]
            return True
        for j in np.flatnonzero(row):
            save=row.copy();row[:]=False;row[j]=True
            if dfs(d.copy(),depth+1):return True
            row[:]=save
    try:out['status']='SAT' if dfs(d,0) else 'UNSAT'
    except TimeoutError:out['status']='UNKNOWN'
    print(case,out['status'],out['nodes'],out['depth'],out.get('inputs'),out.get('fail'),flush=True)
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(4) as pool:
        controls=list(pool.map(run,[(i,True,2114+i) for i in (0,1)]))
        assert all(x['status']=='SAT' for x in controls)
        results=list(pool.map(run,[(i,j,0) for i,j in product((0,1),repeat=2)]))
    files=[P,src,keyfile]+[P.with_name('four_binary_'+s+'.py') for s in ('feed','domains','stutter')]
    P.with_suffix('.json').write_text(json.dumps(dict(controls=controls,results=results,coordinates='raw zero-based header-inclusive common at 25. end exclusive',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))
