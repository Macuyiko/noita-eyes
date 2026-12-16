import itertools
import json
import random
from pathlib import Path

from ortools.sat.python import cp_model

from run import ANCHORS, CORPUS, FIT, HERE, K, groups, physical, sha


def alignments(names,rows):
    out=[]
    for p,q in itertools.combinations(range(len(rows)),2):
        t=1
        while t<min(len(rows[p]),len(rows[q])) and rows[p][t]==rows[q][t]:
            out.append((p,q,t))
            t+=1
    assert all(any((p,q,t) in out for t in (1,2)) for p,q in itertools.combinations(range(len(rows)),2))
    return out


def classes(words,perm,edges):
    owner=list(range(K))
    def root(h):
        while owner[h]!=h:
            owner[h]=owner[owner[h]]
            h=owner[h]
        return h
    used={u for w in words for u in w}
    for p,q,t in edges:
        a=root(perm[p][words[p][t]])
        b=root(perm[q][words[q][t]])
        owner[max(a,b)]=min(a,b)
    return [[u for u in sorted(used) if root(u)==r] for r in sorted({root(v) for v in used})]


def optimize(words,names,leaves,edges,seconds,workers,log=None):
    used=sorted({u for w in words for u in w})
    m=cp_model.CpModel()
    reps=[]
    for i in range(K):
        d=[x for x in used if x<=i]
        reps.append(m.new_int_var_from_domain(cp_model.Domain.from_values(d),f'rep{i}') if i in used else i)
    terms=[]
    for i in used:
        m.add_element(reps[i],reps,reps[i])
        leader=m.new_bool_var(f'leader{i}')
        m.add(reps[i]==i).only_enforce_if(leader)
        m.add(reps[i]!=i).only_enforce_if(~leader)
        terms.append(leader)
    setups=[list(range(K)) for _ in words]
    for p,(name,word) in enumerate(zip(names,words)):
        if name in ANCHORS:
            continue
        for g in leaves:
            pool=sorted(set(g)&set(word))
            if len(pool)<2:
                continue
            variables=[]
            for i in pool:
                x=m.new_int_var_from_domain(cp_model.Domain.from_values(pool),f'perm{p}_{i}')
                variables.append(x)
                setups[p][i]=x
            m.add_all_different(variables)

    # Equalities between actors that cannot be permuted are unavoidable.
    static=[]
    labels={}
    def meaning(p,u):
        index=setups[p][u]
        if isinstance(index,int):
            return reps[index]
        if (p,u) not in labels:
            bit=m.new_int_var(0,K-1,f'meaning{p}_{u}')
            m.add_element(index,reps,bit)
            labels[p,u]=bit
        return labels[p,u]

    for p,q,t in edges:
        a,b=words[p][t],words[q][t]
        m.add(meaning(p,a)==meaning(q,b))
        if isinstance(setups[p][a],int) and isinstance(setups[q][b],int):
            static.append((p,q,t))
    upper=len(classes(words,[list(range(K)) for _ in words],static))
    m.add(sum(terms)<=upper)
    m.maximize(sum(terms))
    s=cp_model.CpSolver()
    s.parameters.max_time_in_seconds=seconds
    s.parameters.num_search_workers=workers
    s.parameters.random_seed=1200
    if log:
        messages=[]
        s.parameters.log_search_progress=True
        s.parameters.log_to_stdout=False
        s.log_callback=messages.append
    z=s.solve(m)
    d=dict(status=s.status_name(z),fixed_edge_count=len(static),fixed_upper=upper,
           objective=s.objective_value,bound=s.best_objective_bound,seconds=s.wall_time,branches=s.num_branches)
    if log:
        log.write_text('\n'.join(messages),encoding='utf-8')
        d['log_sha256']=sha(log.read_bytes())
    if z in (cp_model.FEASIBLE,cp_model.OPTIMAL):
        permutation=[[s.value(t) for t in row] for row in setups]
        resulting=classes(words,permutation,edges)
        assert len(resulting)>=round(s.objective_value)
        if z==cp_model.OPTIMAL:
            assert len(resulting)==round(s.objective_value)==round(s.best_objective_bound)
        d.update(permutation=permutation,components=resulting)
    return d


def tiny():
    rng=random.Random(1200)
    n=16
    for _ in range(n):
        names=['E2','E1','W1']
        words=[[0,1,2,3]+rng.choices(range(4),k=8) for _ in names]
        for p in range(3):
            rng.shuffle(words[p])
        candidates=[(p,q,t) for p,q in itertools.combinations(range(3),2) for t in range(12)]
        edges=rng.sample(candidates,k=12)
        perms=[list(range(K)),[1,0,*list(range(2,K))]]
        expected=max(len(classes(words,[perms[0],x,y],edges)) for x in perms for y in perms)
        result=optimize(words,names,[[0,1]],edges,2,1)
        assert result['status']=='OPTIMAL' and len(result['components'])==expected
    return n


def main():
    ct=CORPUS.read_bytes()
    data=json.loads(ct)
    names=data['names']
    source=FIT.read_bytes()
    witness=json.loads(source)
    words=[witness['panels'][p]['word'] for p in names]
    rows=[data['full'][p] for p in names]
    decks=[witness['panels'][p]['deck'] for p in names]
    assert sum(map(len,rows))==1036
    chart=witness['recipe']
    allowed=groups(chart)
    opens=alignments(names,rows)
    extra=[]
    for a,b,l,r in [('E1','W1',29,33),('E1','W1',37,50),('E4','E5',25,28),('E4','E5',29,32)]:
        p,q=names.index(a),names.index(b)
        assert rows[p][l:r]==rows[q][l:r]
        extra.extend((p,q,t) for t in range(l,r))
    scopes=[('openings',opens),('openings_and_returns',opens+extra),
            ('fixed_openings',[(p,q,t) for p,q,t in opens if names[p] in ANCHORS and names[q] in ANCHORS])]
    base=dict(corpus_sha256=sha(ct),witness_sha256=sha(source),code_sha256=sha(Path(__file__).read_bytes()),tiny=tiny(),cases=[])
    for name,edges in scopes:
        log=HERE/f'prefix_{name}.log'
        result=optimize(words,names,allowed,edges,15,16,log)
        result.update(name=name,edges=edges,log=log.name)
        if 'permutation' in result:
            assert [physical(chart,d,w,p) for d,w,p in zip(decks,words,result['permutation'])]==rows
        base['cases'].append(result)
        (HERE/'prefix.json').write_text(json.dumps(base,indent=2)+'\n',encoding='utf-8')
        print(name,len(edges),result['status'],result['objective'],result['bound'],result['fixed_upper'],flush=True)


if __name__=='__main__':
    main()
