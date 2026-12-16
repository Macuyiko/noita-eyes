from lag_dense import *
import time
file=Path(__file__)
def chunk(args):
    b,cap,batch=args
    sol,H=encode(base=b,limit=40)
    res=[]
    for h in batch:
        sol.conf_budget(cap)
        q=sol.solve_limited(assumptions=[-e for i,e in enumerate(H)if i not in h])
        res.append((h,str(q)))
    sol.delete()
    return res
if __name__=='__main__':
    a=list(layouts(41))+list(layouts(40))
    start=time.monotonic()
    with ProcessPoolExecutor(max_workers=9)as ex:
        c=Counter()
        with file.with_suffix('.jsonl').open('w')as stream:
            for batch in ex.map(chunk,[(1,10000,a[j:j+128])for j in range(0,len(a),128)]):
                for h,status in batch:
                    c[status]+=1
                    print(json.dumps([h,status]),file=stream)
                stream.flush()
                if sum(c.values())%1280==0:print(c,time.monotonic()-start,flush=True)
    print(c,time.monotonic()-start)
