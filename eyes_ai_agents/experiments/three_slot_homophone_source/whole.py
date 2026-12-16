import json
from pathlib import Path

from ortools.sat.python import cp_model

from repair import IDs, solve, splits
from run import BASE, CORPUS, HERE, PRIOR, ROOT, sha


def exact(chars,row,allowed,seconds,log):
    dims=IDs(chars)
    count=max(dims)+1
    n=83
    assert count<41
    m=cp_model.CpModel()
    first=set()
    plus=[m.new_bool_var(f'alias{i}') for i in range(len(row))]
    owner=m.new_int_var(0,count-1,'owner')
    m.add_bool_or(plus)
    for i,c in enumerate(dims):
        if c not in first:
            first.add(c)
            m.add(plus[i]==0)
        m.add(owner==c).only_enforce_if(plus[i])
    if allowed is not None:
        span,table=allowed
        rows=[]
        for symbol,sites in table:
            # The first code of a character in the full panel can be either
            # side of the corresponding split inside the reduced interval.
            code=dims[chars.index(symbol)]
            rows.append([code]+[int(t in sites) for t in span])
            rows.append([code]+[int(chars[t]==symbol and t not in sites) for t in span])
        assert rows
        m.add_allowed_assignments([owner]+[plus[t] for t in span],rows)

    levels=[m.new_int_var(1,41,f'depth{i}') for i in range(count+1)]+[1]*(40-count)
    slot_depth=[0,*[d for v in levels for d in (v,v)]]
    join=[]
    for i in range(count+1):
        z=m.new_int_var(0,82,f'join{i}')
        d=m.new_int_var(0,40,f'parent{i}')
        m.add_element(z,slot_depth,d)
        m.add(d<levels[i])
        join.append(z)
    updates=[]
    for i,(c,alias) in enumerate(zip(dims,plus)):
        h=m.new_int_var_from_domain(cp_model.Domain.from_values([2*c+1,2*count+1]),f'head{i}')
        m.add(h==2*c+1+2*(count-c)*alias)
        z=m.new_int_var(0,82,f'attachment{i}')
        m.add(z==join[c]).only_enforce_if(~alias)
        m.add(z==join[count]).only_enforce_if(alias)
        updates.append((h,h+1,z))

    def shift(current,t,tag,reverse):
        places=updates[t]
        after=m.new_int_var(0,n-1,f'position{tag}')
        if not reverse:
            m.add(current!=places[0])
        src=[0,1,2] if reverse else [1,2]
        flags=[]
        for i in src:
            q=m.new_bool_var(f'pick{tag}_{i}')
            m.add(current==places[i]).only_enforce_if(q)
            m.add(current!=places[i]).only_enforce_if(~q)
            change=(i-1 if reverse else i+1)%3
            m.add(after==places[change]).only_enforce_if(q)
            flags.append(~q)
        m.add(after==current).only_enforce_if(flags)
        return after

    for a,b in BASE['returns'](row):
        loc=updates[a][1]
        for t in range(a+1,b):
            loc=shift(loc,t,f'r{a}_{t}',False)
        m.add(loc==updates[b][0])

    entries={}
    for i,c in enumerate(row):
        if c in entries:
            continue
        loc=updates[i][0]
        for t in range(i-1,-1,-1):
            loc=shift(loc,t,f'p{i}_{t}',True)
        entries[c]=loc
    m.add_all_different(entries.values())
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=seconds
    solver.parameters.num_search_workers=16
    solver.parameters.random_seed=1199
    messages=[]
    solver.parameters.log_search_progress=True
    solver.parameters.log_to_stdout=False
    solver.log_callback=messages.append
    status=solver.solve(m)
    log.write_text('\n'.join(messages),encoding='utf-8')
    outcome=dict(status=solver.status_name(status),seconds=solver.wall_time,branches=solver.num_branches,
                 conflicts=solver.num_conflicts,log_sha256=sha(log.read_bytes()),log=log.name)
    if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
        recipe=[solver.value(z) for z in join]+[0]*(40-count)
        deck=[None]*83
        for c,loc in entries.items():
            deck[solver.value(loc)]=c
        unused=iter(sorted(set(range(83))-entries.keys()))
        deck=[next(unused) if c is None else c for c in deck]
        word=[count if solver.value(x) else c for c,x in zip(dims,plus)]
        assert BASE['physical'](recipe,deck,word)==row
        relations={}
        for u,c in zip(word,chars):
            assert relations.setdefault(u,c)==c
        assert len(set(word))==count+1
        outcome.update(recipe=recipe,deck=deck,word=word,extra_meaning=chars[dims.index(solver.value(owner))])
    return outcome


def main():
    data=CORPUS.read_bytes()
    ct=json.loads(data)
    assert sum(map(len,ct['full'].values()))==1036
    prior=(HERE/'repair.json').read_bytes()
    base=json.loads(prior)
    assert base['code_sha256']==sha((HERE/'repair.py').read_bytes())
    source=dict(BASE['profiles'](BASE['body']((ROOT/BASE['BOOKS']['kjv']).read_bytes())))['visible']
    full=ct['full']['E5']
    a,b=base['interval']
    sample=source[2541053+a:2541053+b]
    assert sha(sample.encode())==base['text_sha256']
    results=dict(corpus_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),
                 first_sha256=sha(prior),remaining=[],full=[])
    opts=sorted(splits(sample),key=lambda item:(len(item[1]),item[1],item[0]))
    assert len(opts)==base['candidate_count']==35
    options=[]
    for idx,(c,splits_here,word) in enumerate(opts):
        if idx<len(base['cases']):
            row=base['cases'][idx]
            assert row['word']==word and row['character']==c
        else:
            supports=all(any(word[t] in (word[x],word[y]) for t in range(x+1,y))
                         for x,y in BASE['returns'](full[a:b]))
            log=HERE/f'extend_core_{idx}.log'
            row=solve(word,full[a:b],41,10,16,log) if supports else dict(status='ENDPOINT')
            row.update(character=c,raw_sites=[a+t for t in splits_here],word=word)
            if supports:
                row['log']=log.name
            results['remaining'].append(row)
            print('core',c,row['raw_sites'],row['status'],flush=True)
        if row['status'] not in ('ENDPOINT','INFEASIBLE'):
            options.append((c,[t+a-3 for t in splits_here]))
    results['retained_core']=options
    word=json.loads((ROOT/'experiments/three_slot_joint_partition/all_93.json').read_bytes())['panels']['E5']['word'][3:]
    active=list(dict.fromkeys(word))
    # Merge two active meanings, still leaving all original actor choices unknown.
    control=''.join(chr(65+(active[0] if x==active[1] else x)) for x in word)
    assert len(set(word))==len(set(control))+1
    target=source[2541056:2541053+len(full)]
    assert len(target)==len(control)==len(full)-3
    for kind,plain,filters in [('plant',control,None),('text',target,(range(a-3,b-3),options))]:
        log=HERE/f'exact_whole_{kind}.log'
        r=exact(plain,full[3:],filters,35,log)
        r.update(kind=kind,text_sha256=sha(plain.encode()))
        results['full'].append(r)
        (HERE/'whole.json').write_text(json.dumps(results,indent=2)+'\n',encoding='utf-8')
        print('whole',kind,r['status'],r['seconds'],flush=True)
        if kind=='plant' and 'recipe' not in r:
            break


if __name__=='__main__':
    main()
