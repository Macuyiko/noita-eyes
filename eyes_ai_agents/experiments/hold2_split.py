from hold2_dist import *
src=Path(__file__)
h.exe=exe.with_name('hold2_split.exe')
def desc2(rows):
    s=describe(rows);lines=s.splitlines()
    lags=list(map(int,lines[0].split()))[1:]
    nodes=[tuple(map(int,v.split())) for v in lines[2:2+int(lines[1])]]
    rr=[]
    for j,(p,x) in enumerate(nodes):
        i=p
        for l in range(1,16):
            if i<0:break
            if nodes[i][1]==x:
                rr.append((i,j,lags.index(l)));break
            i=nodes[i][0]
    return s+f'8 {len(rr)}\n'+''.join(f'{i} {j} {l}\n'for i,j,l in rr)
if __name__=='__main__':
    h.desc=desc2;h.run=plant
    tests=[control(p) for p in pairs]
    h.run=run
    src.with_suffix('.json').write_text(json.dumps(tests))
    d=desc2(D)
    jobs=[(p,5)for p in [(0,1),(0,2),(81,1),(20,22),(26,28),(40,42)]]
    jobs+=[(p,6)for p in pairs if p[0] in (0,81) or p in [(20,22),(26,28),(40,42)] or ((p[0]|p[1])%2 and p[0] in (13,16,19,20,27,32,39,40))]
    with ThreadPoolExecutor(max_workers=8)as ex,src.with_suffix('.jsonl').open('w')as stream:
        from concurrent.futures import as_completed
        for f in as_completed([ex.submit(run,p,k,75,(),d) for p,k in jobs]):
            row=f.result();print(row,flush=True);print(json.dumps(row),file=stream,flush=True)
