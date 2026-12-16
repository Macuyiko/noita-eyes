"""Retrospective one-cell ambiguity at the full-policy 37-head minimum period."""
import json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from phase_charts import ROOT, traces, fit, check_replay
from local_width import sha


def pattern(row):
    seen={}
    return [seen.setdefault(c,len(seen)) for c in row]


def preserves(rows,windows):
    return all(pattern(rows[p][i:i+n])==pattern(rows[r][j:j+n]) for p,i,r,j,n in windows)


def test(args):
    rows,windows,r,j,c=args
    rows[r][j]=c
    row=rows[r]
    if c in (row[j-1],row[j+1]):
        return r,j,c,'double',False
    iso=preserves(rows,windows)
    if not iso:
        return r,j,c,'pattern',False
    ties={(p,i+t,s,h+t) for p,i,s,h,n in windows for t in range(n)}
    status,charts=fit(traces(rows),23,37,sorted(ties))
    if charts:
        check_replay(rows,charts,ties)
    return r,j,c,status,True


if __name__=='__main__':
    path=ROOT/'data/corpus.json'
    rel=ROOT/'data/relations.json'
    rows=json.loads(path.read_text())['full']
    windows=json.loads(rel.read_text())['windows']
    maximal=[w for w in windows if not any(w!=v and w[0]==v[0] and w[2]==v[2] and
             w[1]-v[1]==w[3]-v[3] and v[1]<=w[1] and w[1]+w[4]<=v[1]+v[4] for v in windows)]
    sites=set()
    for _,_,r,j,n in maximal:
        segment=rows[r][j:j+n]
        sites.add((r,j+max(t for t,x in enumerate(segment) if segment.count(x)==1)))
    # Each worker receives an independent panel copy for the substitution.
    with ProcessPoolExecutor(max_workers=12) as pool:
        results=list(pool.map(test,((rows,windows,r,j,c) for r,j in sorted(sites) for c in range(83))))
    report={}
    for r,j in sorted(sites):
        sub=[v for p,i,*v in results if (p,i)==(r,j)]
        baseline=[c for c,_,ok in sub if ok]
        feasible=[c for c,status,_ in sub if status=='fit']
        assert rows[r][j] in feasible
        report[f'{r}[{j}]']=dict(actual=rows[r][j],baseline=baseline,feasible=feasible,
                                  unknown=[c for c,status,_ in sub if status=='unknown'])
    output=dict(sites=report,hashes={p.name:sha(p) for p in [path,rel,Path(__file__),Path(__file__).with_name('phase_charts.py')]},
                selection='last singleton on right side of each maximal stored alignment; all data exposed',
                coords='raw zero-based; separate masks with all other cells known')
    Path(__file__).with_suffix('.json').write_text(json.dumps(output))
    print([(p,len(v['baseline']),len(v['feasible']),len(v['unknown'])) for p,v in report.items()])
