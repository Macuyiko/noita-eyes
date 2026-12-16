import hold2_trials as h
from hold2_trials import *
src=Path(__file__)
h.exe=exe.with_name('hold2_bfs.exe')
def bfs(s):
    v=s.splitlines()
    t=[tuple(map(int,l.split()))for l in v[2:]]
    depth={-1:-1}
    for i,(p,x) in enumerate(t):depth[i]=depth[p]+1
    order=sorted(range(len(t)),key=depth.get)
    ind={i:j for j,i in enumerate(order)};ind[-1]=-1
    return '\n'.join(v[:2])+'\n'+''.join(f'{ind[t[i][0]]} {t[i][1]}\n'for i in order)
def normalize(h):
    parts=[sorted(x//2 for x in h if x%2==r)for r in (0,1)]
    parts.sort(key=len)
    def canon(v):
        if not v:return []
        x=max(v,key=lambda i:(i-v[v.index(i)-1])%41)
        return sorted((i-x)%41 for i in v)
    return [2*x+r for r,v in enumerate(parts)for x in canon(v)]
def planted(p,extra,source):
    return run(p,extra=normalize(extra),source=bfs(source))
if __name__=='__main__':
    even=[p for p in pairs if not (p[0]|p[1])&1]
    d=bfs(data)
    h.run=planted
    tests=[control(p) for p in even]
    h.run=run
    src.with_suffix('.json').write_text(json.dumps(tests))
    cnt={i:sum(max([0]+[b-a for a,b in zip((0,)+v,v)])<=41-((0,)+v)[-1] for v in itertools.combinations(range(1,41),i-1))for i in (1,2,3)}
    for k in (3,4):
        assert run((2,4),k)[3]==sum(cnt[i]*cnt[k-i] for i in range(1,k//2+1))
    jobs=[(p,6)for p in even]+[(p,5)for p in pairs if p not in even]
    with ThreadPoolExecutor(max_workers=6)as ex,src.with_suffix('.jsonl').open('w')as stream:
        from concurrent.futures import as_completed
        for f in as_completed([ex.submit(run,p,k,90,(),d) for p,k in jobs]):
            row=f.result();print(row,flush=True);print(json.dumps(row),file=stream,flush=True)
