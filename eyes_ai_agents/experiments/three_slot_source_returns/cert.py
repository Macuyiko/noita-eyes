import json
from pathlib import Path

from ortools.sat.python import cp_model

from replay import IDs, solve
from run import BOOKS, CORPUS, HERE, ROOT, body, profiles, sha


def direct(word,row):
    n,k=83,max(word)+1
    m=cp_model.CpModel()
    height=[m.new_int_var(1,41,f'd{u}') for u in range(k)]+[1]*(41-k)
    sites=[0]+[v for d in height for v in (d,d)]
    roots=[m.new_int_var(0,82,f'a{u}') for u in range(k)]
    for u,z in enumerate(roots):
        q=m.new_int_var(0,40,f'p{u}')
        m.add_element(z,sites,q)
        m.add(q<height[u])
    deck=list(range(n))
    labels={}
    for t,(u,c) in enumerate(zip(word,row)):
        head,tail=2*u+1,2*u+2
        old=deck[head]
        if c in labels:
            m.add(old==labels[c])
        else:
            labels[c]=old
        if t+1==len(row):
            break
        new=[m.new_int_var(0,82,f'deck{t}_{v}') for v in range(n)]
        m.add_element(roots[u],deck,new[head])
        m.add(new[tail]==old)
        for v in range(n):
            if v in (head,tail):
                continue
            chosen=m.new_bool_var(f'attach{t}_{v}')
            m.add(roots[u]==v).only_enforce_if(chosen)
            m.add(roots[u]!=v).only_enforce_if(~chosen)
            m.add(new[v]==deck[tail]).only_enforce_if(chosen)
            m.add(new[v]==deck[v]).only_enforce_if(~chosen)
        deck=new
    m.add_all_different(labels.values())
    s=cp_model.CpSolver()
    s.parameters.num_search_workers=16
    s.parameters.max_time_in_seconds=12
    s.parameters.random_seed=1198
    result=s.solve(m)
    return dict(status=s.status_name(result),seconds=s.wall_time,branches=s.num_branches)


def main():
    data=CORPUS.read_bytes()
    ct=json.loads(data)
    assert sum(map(len,ct['full'].values()))==1036
    base=(HERE/'replay.json').read_bytes()
    fit=next(c for c in json.loads(base)['cases'] if c['kind']=='text' and c['raw']==3)
    assert fit['status']=='INFEASIBLE'
    full=ct['full']['E5']
    source=dict(profiles(body((ROOT/BOOKS['kjv']).read_bytes())))['visible']
    offset=fit['source_offset']
    assert offset==2541056
    output=dict(corpus_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),
                exact_sha256=sha(base),queries=[])
    tested={}

    def get(a,b):
        if (a,b) not in tested:
            word=IDs(source[offset+a-3:offset+b-3])
            report=solve(word,full[a:b],41,12,16)
            report.update(start=a,stop=b,word=word)
            tested[a,b]=report['status']
            output['queries'].append(report)
            print(a,b,report['status'],report['seconds'],flush=True)
        return tested[a,b]

    lo,hi=3,len(full)
    for depth in (12,24,36,48,60,84,len(full)-3):
        limit=3+depth
        status=get(3,limit)
        if status=='INFEASIBLE':
            hi=limit
            break
        if status in ('FEASIBLE','OPTIMAL'):
            lo=limit
    while lo+1<hi:
        mid=(lo+hi)//2
        status=get(3,mid)
        if status=='INFEASIBLE':
            hi=mid
        elif status in ('FEASIBLE','OPTIMAL'):
            lo=mid
        else:
            break

    a,b=3,hi
    assert get(a,b)=='INFEASIBLE'
    last=b-1
    while a+1<last:
        mid=(a+last)//2
        status=get(mid,b)
        if status=='INFEASIBLE':
            a=mid
        elif status in ('OPTIMAL','FEASIBLE'):
            last=mid
        else:
            break
    output['reduced']=[a,b]
    output['left_trim']=get(a+1,b)
    output['right_trim']=get(a,b-1)
    output['direct']=direct(IDs(source[offset+a-3:offset+b-3]),full[a:b])
    (HERE/'cert.json').write_text(json.dumps(output,indent=2)+'\n',encoding='utf-8')
    print('Reduced',output['reduced'],output['left_trim'],output['right_trim'],output['direct'],flush=True)


if __name__=='__main__':
    main()
