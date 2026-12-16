"""Independent table axioms, generator-orbit conjugacy and root certificates."""
import collections,hashlib,itertools,json,math,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def permutation_order(p):
    unseen=set(range(len(p)));lengths=[]
    while unseen:
        x=min(unseen);start=x;length=0
        while x in unseen:unseen.remove(x);x=p[x];length+=1
        assert x==start;lengths.append(length)
    return math.lcm(*lengths)
def closure(T,e,gens):
    reached={e};pending={e}
    while pending:
        x=pending.pop()
        for g in gens:
            y=T[g][x]
            if y not in reached:reached.add(y);pending.add(y)
    return reached
def generators(T,e):
    gens=[];seen={e}
    for g in range(72):
        if g not in seen:gens.append(g);seen=closure(T,e,gens)
    assert len(seen)==72;return gens
def conjugacy_orbits(T,e,objects,as_set=False):
    inv=[next(i for i in range(72)if T[i][g]==e)for g in range(72)];gens=generators(T,e);gens+=list({inv[g]for g in gens})
    unseen=set(objects);classes=[]
    while unseen:
        root=min(unseen);seen={root};pending={root}
        while pending:
            x=pending.pop()
            for g in gens:
                if as_set:y=tuple(sorted(T[T[g][h]][inv[g]]for h in x))
                else:y=T[T[g][x]][inv[g]]
                if y not in seen:seen.add(y);pending.add(y)
        classes.append(sorted(seen));unseen-=seen
    return classes
def raw(rows,trim=0):
    out=[]
    for a,s,e,b,t in [('E4',68,102,'W4',71),('W1',29,57,'E2',34)]:
        m={}
        for i in range(trim,e-s):
            x,y=rows[a][s+i],rows[b][t+i];assert m.get(x,y)==y;m[x]=y
        assert len(set(m.values()))==len(m);out.append(m)
    return out
def connected(ms,root=77):
    edges=collections.defaultdict(set)
    for m in ms:
        for x,y in m.items():edges[x].add(y);edges[y].add(x)
    seen={root};pending={root}
    while pending:
        x=pending.pop();new=edges[x]-seen;seen|=new;pending|=new
    return sorted(seen)
def action_case(T,case):
    H=set(case['H']);cosets=list(map(frozenset,case['points']));index={c:i for i,c in enumerate(cosets)}
    assert len(cosets)==len(index)==24 and set().union(*cosets)==set(range(72))
    assert all(len(c)==3 and c==frozenset(T[next(iter(c))][h]for h in H)for c in cosets)
    actions=[]
    for g in range(72):actions.append([index[frozenset(T[g][x]for x in c)]for c in cosets])
    assert actions==case['actions'];return actions
def check_fit(ms,nodes,case,fit):
    assert fit['group']==case['group']and fit['H']==case['H'];ops=[]
    for m in ms:ops.extend([m,{v:k for k,v in m.items()}])
    keys=set();hits=0
    for rec in fit['records']:
        ci,r=rec['candidate'],rec['root'];keys.add((ci,r));A,B,F=case['candidates'][ci]
        aa,bb=case['actions'][A],case['actions'][B];perms=[aa,[aa.index(i)for i in range(24)],bb,[bb.index(i)for i in range(24)]]
        q={int(k):v for k,v in rec['assigned'].items()};assert q[77]==r and len(q)==len(set(q.values()))
        # Only accept coordinates forced by an explicit matching path from root.
        seen={77};pending={77}
        while pending:
            x=pending.pop()
            for op,m in enumerate(ops):
                if x in m and m[x]in q and q[m[x]]==perms[op][q[x]]and m[x]not in seen:seen.add(m[x]);pending.add(m[x])
        assert seen==set(q)
        f=rec['failure']
        if f:
            x,y,op=f['x'],f['y'],f['op'];assert ops[op][x]==y;z=perms[op][q[x]]
            if f['kind']=='edge':assert q[y]==f['actual']and z==f['required']and q[y]!=z
            else:assert y not in q and q[f['other']]==z==f['point']
        else:
            assert set(q)==set(nodes)and all(q[y]==perms[op][q[x]]for op,m in enumerate(ops)for x,y in m.items()if x in q);hits+=1
    assert keys==set(itertools.product(range(len(case['candidates'])),range(24)))
    assert len(keys)==len(fit['records'])and hits==len(fit['hits']);return hits
def main():
    start=time.monotonic();result=json.loads((HERE/'result.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes());cat=json.loads((HERE/'catalogue.json').read_bytes())
    for p,h in result['hashes'].items():assert sha(ROOT/p)==h
    assert result['complete']and cat['count']==50 and [g['id']for g in cat['groups']]==[[72,i]for i in range(1,51)]
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    actual=raw(rows);nodes=connected(actual);assert nodes==inp['nodes']and len(nodes)==23
    assert actual==[{int(k):v for k,v in m.items()}for m in inp['maps']]
    trim=raw(rows,1);assert connected(trim)==nodes
    assert all({x:y for x,y in m.items()if x in nodes}=={x:y for x,y in t.items()if x in nodes}for m,t in zip(actual,trim))
    for ms in (actual,trim):
        A,B=ms;assert B[A[77]]==77 and B[A[22]]==26 and B[A[26]]==40 and A[B[79]]==79 and A[B[13]]==31
        chain=[33]
        for _ in range(6):chain.append(A[chain[-1]])
        assert chain==[33,77,79,63,31,69,17]and [20,B[20],B[B[20]],B[B[B[20]]]]==[20,19,49,31]
    tables={g['id'][1]:g for g in cat['groups']};models=inp['models'];expected_models=set();associative_triples=0
    for rec,invrec in zip(cat['groups'],inp['inventory']):
        ident=rec['id'][1];T=rec['table'];e=rec['identity'];assert invrec['group']==ident
        assert len(T)==72 and all(sorted(row)==list(range(72))for row in T)
        assert all(T[e][i]==i and T[i][e]==i for i in range(72))
        for a in range(72):
            for b in range(72):assert T[T[a][b]]==[T[a][T[b][c]]for c in range(72)]
        associative_triples+=72**3
        orders=[permutation_order(row)for row in T];assert orders==invrec['orders']
        ac=conjugacy_orbits(T,e,[g for g in range(72)if orders[g]>=7]);assert {frozenset(c)for c in ac}=={frozenset(c)for c in invrec['Aclasses']}
        Hs={tuple(sorted((e,g,T[g][g])))for g in range(72)if orders[g]==3};hc=conjugacy_orbits(T,e,Hs,True)
        recorded={frozenset(tuple(h)for h in c['conjugates'])for c in invrec['Hclasses']}
        assert recorded=={frozenset(c)for c in hc}
        for Hrec in invrec['Hclasses']:
            H=Hrec['H'];assert H==list(min(tuple(x)for x in Hrec['conjugates']))and Hrec['normal']==(len(Hrec['conjugates'])==1)
            if not Hrec['normal']:expected_models.add((ident,tuple(H)))
        for mi in invrec['cases']:assert models[mi]['group']==ident
    assert {(m['group'],tuple(m['H']))for m in models}==expected_models and len(models)==len(expected_models)
    for case in models:
        rec=tables[case['group']];T=rec['table'];e=rec['identity'];orders=inp['inventory'][case['group']-1]['orders'];actions=action_case(T,case)
        expected=set()
        for cls in inp['inventory'][case['group']-1]['Aclasses']:
            A=min(cls)
            for B in range(72):
                F=T[A][B]
                if orders[B]>=4 and orders[F]==3 and any(i==x for i,x in enumerate(actions[F]))and len(closure(T,e,[A,B]))==72:expected.add((A,B,F))
        assert expected==set(map(tuple,case['candidates']))and len(expected)==len(case['candidates'])
    eligible=[m for m in models if m['candidates']];source_hits=[]
    for src,source_case,fits in zip(inp['sources'],[eligible[0],eligible[-1]],result['sources']):
        assert src['group']==source_case['group'];chart={int(k):v for k,v in src['chart'].items()};assert len(chart)==len(set(chart.values()))==24
        sm=[{int(k):v for k,v in m.items()}for m in src['maps']];snodes=connected(sm);assert set(snodes)==set(chart)
        for m,g in zip(sm,src['generators']):assert all(chart[y]==source_case['actions'][g][chart[x]]for x,y in m.items())
        cases=[m for m in models if m['group']==src['group']];assert len(cases)==len(fits)
        hits=sum(check_fit(sm,snodes,c,f)for c,f in zip(cases,fits));assert hits>0;source_hits.append(hits)
    assert len(result['actual'])==len(models)
    actual_hits=sum(check_fit(actual,nodes,c,f)for c,f in zip(models,result['actual']));assert actual_hits==0
    # Explicit S4 x C3 isomorphism sanity-checks one exported catalogue table.
    oldpath=ROOT/'experiments/four_card_ternary72/inputs.json';old=json.loads(oldpath.read_bytes());iso=result['known_isomorphism'];assert sha(oldpath)==iso['previous_sha256']
    mapping=iso['mapping'];assert sorted(mapping)==list(range(72));T=tables[iso['group']]['table'];elements=[tuple(3*p[x]+(t+z)%3 for x in range(4)for t in range(3))for z,p in old['group']];index={g:i for i,g in enumerate(elements)}
    for a,b in itertools.product(range(72),repeat=2):assert mapping[index[tuple(elements[a][elements[b][i]]for i in range(12))]]==T[mapping[a]][mapping[b]]
    assert not any(m%n==0 and m//n>=3 for m in (73,74)for n in range(23,m+1))
    out=dict(passed=True,groups=50,associativity_triples=associative_triples,subgroup_cases=len(models),eligible_cases=len(eligible),
             candidate_pairs=sum(len(m['candidates'])for m in models),rejected_roots=sum(len(f['records'])for f in result['actual']),source_hits=source_hits,
             trusted_classification=dict(gap=cat['gap'],smallgrp=cat['smallgrp'],order=72,count=50),conditional_state_lower_bound=75,
             seconds=time.monotonic()-start,hashes={p:sha(HERE/p)for p in ['PLAN.md','SOURCES.md','export.g','catalogue.json','run.py','check.py','inputs.json','result.json']})
    (HERE/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':main()
