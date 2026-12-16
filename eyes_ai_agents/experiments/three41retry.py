from three41sat import *
import time
def retry(job):
    idx,g,hs,rs,L,cap=job
    buf=pack(rs)
    ds=[domains(g,buf,h) for h in hs]
    t=time.time()
    with Cadical195() as s:
        if len(hs)==1:
            for i in range(83):s.add_clause([i+1 if hs[0]>>i&1 else -i-1])
        root=build(s,[r[:L] for r in rs],g,ds)
        res=[]
        for H,d in zip(hs,ds):
            pins=[i+1 if H>>i&1 else -i-1 for i in range(83)]
            pins.extend(-v for (i,c),v in root.items() if not (d[c]>>i&1))
            s.conf_budget(cap)
            res.append(str(s.solve_limited(assumptions=pins)))
        return idx,g,hs,res,s.accum_stats()['conflicts'],time.time()-t
if __name__=='__main__':
    rows=list(json.loads(C.read_bytes())['full'].values())
    old=P.with_name('three41rest.jsonl')
    i,g,hs,vs=next(x for x in map(json.loads,old.read_text().splitlines()) if 'None' in x[3])
    for L in (10,16,24,40,65,137):
        h=[hs[vs.index('None')]]
        result=retry((i,g,h,rows,L,15000))
        print(L,result[3:],flush=True)
