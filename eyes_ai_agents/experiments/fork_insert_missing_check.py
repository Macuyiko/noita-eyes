from fork_insert_missing_run import *
from concurrent.futures import ProcessPoolExecutor
P=Path(__file__)
def ext(case):
    ts,k=case
    ok=[]
    for i in range(1,len(data[k])+1):
        if any(min(i,t)<min(len(data[k]),len(data[l])) and (i==t)!=(data[k][min(i,t)]==data[l][min(i,t)]) for l,t in ts.items()):continue
        u=ts|{k:i}
        if screen(data,u,allties+implied)=='open':ok.append(u)
    return ok
if __name__=='__main__':
    todo=[{'E4':t,'E5':min(t+1,114)} for t in range(21,120) if t not in (28,29,108,109)]
    out=[]
    with ProcessPoolExecutor(8) as pool:
        for k in ('W4','W1','E2'):
            todo=[x for batch in pool.map(ext,[(ts,k) for ts in todo],chunksize=3) for x in batch]
            print(k,len(todo),[sorted({r[l] for r in todo}) for l in todo[0]],flush=True)
            out.append(todo)
    P.with_suffix('.json').write_text(json.dumps(out))
