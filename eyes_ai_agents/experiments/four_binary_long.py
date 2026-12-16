import four_binary_stutter as f
from four_binary_stutter import *
from concurrent.futures import ProcessPoolExecutor
import time,random
P=Path(__file__)
def run(case):
    end,events,seed=case
    ev=set(events)
    ties=set(range(37,50))
    rows=data
    if seed:
        rng=random.Random(seed)
        z0=rng.sample(range(83),83);q=rng.sample(range(83),83)
        while q.index(0) in H:rng.shuffle(q)
        rows={}
        for k in ('E1','W1','E2'):
            z=z0;rows[k]=[0]*25
            for t in range(25,end if k=='E1' else len(data[k])):
                h=heads[k,t] if k!='E1' else 0 if t in ev else heads['W1',t] if t in ties else rng.choice(sorted(H-{0}))
                rows[k].append(z[h])
                z=z[1:]+z[:1] if h else [z[i] for i in q]
    f.propagate_m=lambda d,e:(d,e)
    assert len(ev)<=8
    d,ed=f.partial(rows,heads,ties,ev,end)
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
                for t in range(25,end if k=='E1' else len(rows[k])):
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
            for t in range(end,len(rows['E1'])):
                h=after.index(rows['E1'][t])
                if not legal(h,used) or h==q.index(0):
                    out['fail']=[t,rows['E1'][t],h];break
                used.add(h);after=after[1:]+after[:1] if h else [after[i] for i in q]
            return True
        for j in np.flatnonzero(row):
            save=row.copy();row[:]=False;row[j]=True
            if dfs(d.copy(),depth+1):return True
            row[:]=save
    import ctypes as ct,threading,tempfile
    from concurrent.futures import ThreadPoolExecutor
    threading.stack_size(32*1024*1024)
    solve=ct.CDLL(str(Path(tempfile.gettempdir())/'eyes2114free.dll')).solve
    hint=[np.argsort(v['roots']['E2'])]
    for s,r,t in ed:hint.append(np.argsort(v['perm'])[(hint[s]-t)%83])
    hint=np.array(hint+[v['perm']],dtype=np.int32)
    edges=np.array(ed,dtype=np.int32)
    res=np.zeros(2+len(hint)*83,dtype=np.int32)
    out['search']=[]
    for ban in [10,11]:
        dd=d.copy()
        for t in range(25,end):
            if t in ev:continue
            u=[x for x in ev if x<t]
            s=7+len(u) if u else 0
            dd[s,rows['E1'][t],(ban+t-(max(u)+1 if u else 25))%83]=False
        with ThreadPoolExecutor(1) as pool:
            ok=pool.submit(solve,ct.c_void_p(dd.ctypes.data),ct.c_void_p(edges.ctypes.data),len(dd)-1,ct.c_void_p(hint.ctypes.data),30000 if seed else 120000,ct.c_void_p(res.ctypes.data)).result()
        out['search'].append([ban,ok,int(res[0]),int(res[1])])
        if ok==1:
            win=np.eye(83,dtype=bool)[res[2:].reshape(-1,83)]
            assert (win<=dd).all()
            start=time.monotonic()
            assert dfs(win,0)
            out['status']='SAT'
            break
    else:out['status']='UNKNOWN' if any(r[1]<0 for r in out['search']) else 'UNSAT'
    out['nodes']=out['search']
    print(case,out['status'],out['nodes'],out['depth'],out.get('inputs'),out.get('fail'),flush=True)
    return out
if __name__=='__main__':
    with ProcessPoolExecutor(8) as pool:
        from four_binary_stutter_audit import independent
        controls=list(pool.map(run,[(50,[26,27,34,35],2114),(50,[26],2115)]))
        assert all(x['status']!='UNSAT' for x in controls)
        todo=[]
        checks=[]
        for m in product([0,1],repeat=4):
            ev={26}|{t for t,b in zip([27,34,35,36],m) if b}
            hit=partial(data,heads,set(range(37,50)),ev,50)
            assert independent(data,heads,set(range(37,50)),ev,50)==hit
            checks.append([sorted(ev),hit])
            if hit:todo.append((50,sorted(ev),0))
        results=list(pool.map(run,todo))
    files=[P,src,keyfile,P.with_name('four_binary_stutter_audit.py'),P.with_name('four_binary_free.c')]+[P.with_name('four_binary_'+s+'.py') for s in ('feed','domains','stutter')]
    P.with_suffix('.json').write_text(json.dumps(dict(checks=checks,controls=controls,results=results,coordinates='raw zero-based header-inclusive common at 25. end exclusive',hashes={v.name:sha256(v.read_bytes()).hexdigest() for v in files}),indent=1))

