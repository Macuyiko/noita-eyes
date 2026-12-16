import hashlib
import itertools
import json
from pathlib import Path
import random
import time
from ortools.sat.python import cp_model
from model import build,parity

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
W=[(2,40,2,75,31),(6,58,8,59,32),(6,69,7,72,33),(0,34,1,34,16)]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def save(name,x):(HERE/name).write_text(json.dumps(x,indent=2)+'\n',encoding='utf-8')


def action(p,s,n):
    if s>=n*n:return s
    a,b=divmod(s,n)
    return n*p[b]+p[a] if parity(p) else n*p[a]+p[b]


def compatible(rows,q,windows,n,ps=None):
    normal={c for c,s in enumerate(q) if s<n*n and s//n!=s%n}
    for j,(a,s,b,t,l) in enumerate(windows):
        bit=sum(c in normal for c in rows[a][:s]+rows[b][:t])%2
        candidates=[ps[j]] if ps is not None else itertools.permutations(range(n))
        if not any(parity(p)==bit and all(action(p,q[c],n)==q[d] for c,d in zip(rows[a][s:s+l],rows[b][t:t+l])) for p in candidates):return False
    return True


def fit(name,rows,windows,n=9,aux=2,budget=180,workers=16,fixed=None):
    start=time.monotonic();m,v=build(rows,windows,n,aux,fixed);solver=cp_model.CpSolver()
    solver.parameters.num_search_workers=workers;solver.parameters.random_seed=742;solver.parameters.max_time_in_seconds=max(.001,budget-(time.monotonic()-start));solver.parameters.log_search_progress=True;solver.parameters.log_to_stdout=False
    with (HERE/(name+'.log')).open('w',encoding='utf-8') as f:
        solver.log_callback=lambda s:(f.write(s+'\n'),f.flush());status=solver.solve(m)
    log=(HERE/(name+'.log')).read_text();out=dict(name=name,status=solver.status_name(status),seconds=time.monotonic()-start,native_seconds=solver.wall_time,
             workers=workers,budget=budget,branches=solver.num_branches,conflicts=solver.num_conflicts,
             search_start_lines=[line for line in log.splitlines() if 'Starting search at' in line],log_sha256=sha(HERE/(name+'.log')),
             model_sha256=hashlib.sha256(str(m.proto).encode()).hexdigest(),input_sha256=digest(rows),windows_sha256=digest(windows),
             variables=len(m.proto.variables),constraints=len(m.proto.constraints),stutters=v['stutters'],forced=v['forced'],fixed_key_sha256=digest(fixed) if fixed is not None else None)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        q=[solver.value(s) for s in v['slots']];ps=[[solver.value(s) for s in p] for p in v['actions']]
        assert sorted(q)==list(range(n*n+aux)) and compatible(rows,q,windows,n,ps)
        assert list(map(parity,ps))==[solver.value(s) for s in v['odd']]
        out.update(chart=q,actions=ps,parities=list(map(parity,ps)))
    save(name+'.json',out);print(name,out['status'],round(out['seconds'],3),'branches',out['branches'],'search',out['search_start_lines'],flush=True);return out


def normalized_truth(source):
    labels=source['labels'];q=[labels.index(c) for c in range(83)]
    # Source's actual stutter is (0 1 2). Send it to canonical (6 7 8).
    g=[6,7,8,0,1,2,3,4,5];assert parity(g)==0
    q=[action(g,s,9) for s in q]
    if q.index(81)>q.index(82):q=[82 if s==81 else 81 if s==82 else s for s in q]
    return q


def tiny():
    rng=random.Random(742);fixtures=[];windows=[(0,2,1,2,3)]
    for k in range(12):
        if k<6:
            labels=rng.sample(range(5),5);commands=[[rng.randrange(5) for _ in range(6)] for _ in range(2)];commands[1][2:5]=commands[0][2:5];rows=[]
            for word in commands:
                p=[0,1];row=[]
                for slot in word:
                    row.append(labels[action(p,slot,2)])
                    if slot<4 and slot//2!=slot%2:p=p[::-1]
                rows.append(row)
        else:rows=[[rng.randrange(5) for _ in range(6)] for _ in range(2)]
        count=sum(compatible(rows,q,windows,2) for q in itertools.permutations(range(5)))
        f=fit(f'tiny{k:02}',rows,windows,2,1,10,1)
        assert f['status'] in ('OPTIMAL','INFEASIBLE') and ('chart' in f)==bool(count)
        fixtures.append(dict(rows=rows,windows=windows,valid_charts=count,fit=f))
    return fixtures


def main():
    assert not (HERE/'result.json').exists();start=time.monotonic();sourcepath=ROOT/'experiments/twisted_branch_parity/result.json';sources=json.loads(sourcepath.read_bytes())['sources']
    paths=[ROOT/'data/corpus.json',sourcepath,HERE/'PLAN.md',HERE/'model.py',Path(__file__)];hashes={str(p.relative_to(ROOT)):sha(p) for p in paths}
    fixtures=tiny();known=[]
    for i,s in enumerate(sources):
        q=normalized_truth(s)
        known.append(fit(f'supplied{i}',s['rows'],W,budget=180,fixed=q));assert 'chart' in known[-1]
    save('preflight.json',dict(hashes=hashes,tiny=fixtures,supplied=known))
    out=dict(hashes=hashes,phases=[],actual=None,complete=False);save('result.json',out)
    for i,s in enumerate(sources):
        f=fit(f'source{i}',s['rows'],W);out['phases'].append(f);save('result.json',out)
        if 'chart' not in f:out['stop']='unknown geometry/type recovery gate failed';break
    else:
        full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];rows=[full[x] for x in NAMES];assert sum(map(len,rows))==1036
        out['actual']=fit('actual',rows,W);out['stop']='frozen fits complete'
    out.update(complete=True,seconds=time.monotonic()-start);save('result.json',out)


if __name__=='__main__':main()
