from hold2_bfs import *
src=Path(__file__)
h.exe=exe.with_name('hold2_dist.exe')
def describe(rows):
    s=bfs(desc(rows));lags=list(map(int,s.splitlines()[0].split()))[1:]
    ts=trace(rows)
    g={x:set() for x in ts.values()}
    for k,r in rows.items():
        seen={}
        for i in range(2,len(r)):
            x=ts[k,i]
            if x in seen:g[x].add(lags.index(i-seen[x]))
            seen[x]=i
    return s+str(len(g))+'\n'+''.join(' '.join(map(str,[x,len(v),*sorted(v)]))+'\n'for x,v in g.items())
def plant(p,extra,source):
    if (p[0]|p[1])%2==0:extra=normalize(extra)
    return run(p,extra=extra,source=source)
if __name__=='__main__':
    h.desc=describe;h.run=plant
    tests=[control(p) for p in pairs]
    h.run=run
    src.with_suffix('.json').write_text(json.dumps(tests))
    d=describe(D)
    jobs=[(p,6)for p in pairs if not (p[0]|p[1])&1]+[(p,5)for p in pairs if (p[0]|p[1])&1]+[(p,4)for p in pairs]
    with ThreadPoolExecutor(max_workers=8)as ex,src.with_suffix('.jsonl').open('w')as stream:
        from concurrent.futures import as_completed
        for f in as_completed([ex.submit(run,p,k,55,(),d) for p,k in jobs]):
            row=f.result();print(row,flush=True);print(json.dumps(row),file=stream,flush=True)
