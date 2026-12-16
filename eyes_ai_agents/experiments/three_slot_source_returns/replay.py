import itertools
import json
import random
from pathlib import Path

from ortools.sat.python import cp_model

from run import BOOKS, CORPUS, HERE, ROOT, body, physical, profiles, returns, sha


def IDs(text):
    distinct={}
    return [distinct.setdefault(x,len(distinct)) for x in text]


def solve(word,row,actors,seconds,workers,log=None,return_checks=True):
    n=1+2*actors
    used=max(word)+1
    assert 0<used<=actors
    m=cp_model.CpModel()
    depth=[m.new_int_var(1,actors,f'd{u}') for u in range(used)]+[1]*(actors-used)
    slot_depth=[0]+[d for d in depth for _ in range(2)]
    attach=[]
    for u in range(used):
        z=m.new_int_var(0,n-1,f'z{u}')
        parent=m.new_int_var(0,actors-1,f'up{u}')
        m.add_element(z,slot_depth,parent)
        m.add(parent<depth[u])
        attach.append(z)

    def position(name):
        return m.new_int_var(0,n-1,name)

    def step(p,u,tag,reverse):
        h,t,z=2*u+1,2*u+2,attach[u]
        hit_t=m.new_bool_var('t'+tag)
        hit_z=m.new_bool_var('z'+tag)
        m.add(p==t).only_enforce_if(hit_t)
        m.add(p!=t).only_enforce_if(~hit_t)
        m.add(p==z).only_enforce_if(hit_z)
        m.add(p!=z).only_enforce_if(~hit_z)
        out=position('p'+tag)
        if reverse:
            hit_h=m.new_bool_var('h'+tag)
            m.add(p==h).only_enforce_if(hit_h)
            m.add(p!=h).only_enforce_if(~hit_h)
            m.add(out==h).only_enforce_if(hit_t)
            m.add(out==t).only_enforce_if(hit_z)
            m.add(out==z).only_enforce_if(hit_h)
            m.add(out==p).only_enforce_if([~hit_t,~hit_z,~hit_h])
        else:
            m.add(p!=h)
            m.add(out==z).only_enforce_if(hit_t)
            m.add(out==h).only_enforce_if(hit_z)
            m.add(out==p).only_enforce_if([~hit_t,~hit_z])
        return out

    if return_checks:
        for a,b in returns(row):
            current=2*word[a]+2
            for t in range(a+1,b):
                current=step(current,word[t],f'r{a}_{t}',False)
            m.add(current==2*word[b]+1)
    roots={}
    for a,c in enumerate(row):
        if c in roots:
            continue
        p=2*word[a]+1
        for t in range(a-1,-1,-1):
            p=step(p,word[t],f'o{c}_{t}',True)
        roots[c]=p
    m.add_all_different(roots.values())
    solver=cp_model.CpSolver()
    solver.parameters.max_time_in_seconds=seconds
    solver.parameters.num_search_workers=workers
    solver.parameters.random_seed=1198
    if log:
        messages=[]
        solver.parameters.log_search_progress=True
        solver.parameters.log_to_stdout=False
        solver.log_callback=messages.append
    status=solver.solve(m)
    result=dict(status=solver.status_name(status),seconds=solver.wall_time,conflicts=solver.num_conflicts,
                branches=solver.num_branches,used=used)
    if log:
        log.write_text('\n'.join(messages),encoding='utf-8')
        result['log_sha256']=sha(log.read_bytes())
    if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        recipe=[solver.value(z) for z in attach]+[0]*(actors-used)
        deck=[None]*n
        for card,p in roots.items():
            deck[solver.value(p)]=card
        remaining=iter(sorted(set(range(n))-roots.keys()))
        deck=[next(remaining) if x is None else x for x in deck]
        if return_checks:
            assert emitted(recipe,deck,word)==row
        result.update(recipe=recipe,deck=deck)
    return result


def emitted(routes,deck,word):
    deck=list(deck)
    seen=[]
    for u in word:
        h,t,z=2*u+1,2*u+2,routes[u]
        seen.append(deck[h])
        next_deck=deck.copy()
        next_deck[h],next_deck[t],next_deck[z]=deck[z],deck[h],deck[t]
        deck=next_deck
    return seen


def tiny():
    rng=random.Random(1198)
    recipes=[(0,0),(0,1),(0,2),(3,0),(4,0)]
    all_decks=list(itertools.permutations(range(5)))
    outcomes=[]
    for i in range(36):
        word=IDs(rng.choices((0,1),k=8))
        row=emitted(rng.choice(recipes),rng.choice(all_decks),word)
        if i%2:
            row[i%len(row)]=rng.randrange(5)
        truth=any(emitted(r,d,word)==row for r in recipes for d in all_decks)
        r=solve(word,row,2,2,1)
        assert r['status']==('OPTIMAL' if truth else 'INFEASIBLE')
        outcomes.append(truth)
    return dict(keys=len(recipes)*len(all_decks),cases=len(outcomes),compatible=sum(outcomes))


def main():
    data=CORPUS.read_bytes()
    ct=json.loads(data)
    assert sum(map(len,ct['full'].values()))==1036
    first=(HERE/'result.json').read_bytes()
    history=json.loads(first)
    chosen=next(r for r in history['cases'] if r['book']=='kjv' and r['profile']=='visible')
    text=dict(profiles(body((ROOT/BOOKS['kjv']).read_bytes())))['visible']
    assert sha(text.encode())==chosen['normalized_sha256']
    previous=(ROOT/'experiments/three_slot_joint_partition/all_93.json').read_bytes()
    key=json.loads(previous)
    outcome=dict(corpus_sha256=sha(data),code_sha256=sha(Path(__file__).read_bytes()),
                 source_scan_sha256=sha(first),positive_sha256=sha(previous),tiny=tiny(),cases=[])
    for raw in (1,3):
        entry=next(f for f in chosen['frames'] if f['raw']==raw)['panels']['E5']['after_capacity']
        assert entry['n']==1
        at=entry['first'][0]
        row=ct['full']['E5'][raw:]
        actual=key['panels']['E5']
        assert physical(key['recipe'],actual['deck'],actual['word'])==ct['full']['E5']
        assert at==2541053+raw
        for name,word in [('plant',IDs(actual['word'][raw:])),('text',IDs(text[at:at+len(row)]))]:
            label=f'replay_{name}_{raw}'
            result=solve(word,row,41,20,16,HERE/(label+'.log'))
            result.update(kind=name,label=label,raw=raw,source_offset=at if name=='text' else None,
                          word=word)
            outcome['cases'].append(result)
            (HERE/'replay.json').write_text(json.dumps(outcome,indent=2)+'\n',encoding='utf-8')
            print(label,result['status'],result['seconds'],flush=True)
            if name=='plant' and 'recipe' not in result:
                break


if __name__=='__main__':
    main()
