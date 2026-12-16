"""Independent finite-table, action coverage and forced-root certificate audit."""
import hashlib,importlib.util,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
oldpath=ROOT/'experiments/catalogue72/check.py';spec=importlib.util.spec_from_file_location('oldcheck',oldpath)
old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
def classes(T,e,objects,sets=False):
    n=len(T);inv=[next(h for h in range(n)if T[h][g]==e)for g in range(n)]
    gens=[];generated={e}
    for g in range(n):
        if g not in generated:gens.append(g);generated=old.closure(T,e,gens)
    assert len(generated)==n;gens+=list({inv[g]for g in gens});unseen=set(objects);result=[]
    while unseen:
        seen={min(unseen)};todo=list(seen)
        for x in todo:
            for g in gens:
                y=tuple(sorted(T[T[g][h]][inv[g]]for h in x))if sets else T[T[g][x]][inv[g]]
                if y not in seen:seen.add(y);todo.append(y)
        result.append(sorted(seen));unseen-=seen
    return result
def action(T,case):
    n=len(T);points=list(map(frozenset,case['points']));lookup={p:i for i,p in enumerate(points)};H=case['H']
    assert len(points)==len(lookup)==n//3 and set().union(*points)==set(range(n))
    assert all(len(p)==3 and p==frozenset(T[next(iter(p))][h]for h in H)for p in points)
    result=[[lookup[frozenset(T[g][x]for x in p)]for p in points]for g in range(n)]
    assert result==case['actions'];return result
def fitcheck(maps,nodes,case,fit):
    assert fit['group']==case['group']and fit['H']==case['H'];size=len(case['points']);ops=[]
    for m in maps:ops.extend([m,{y:x for x,y in m.items()}])
    seen=set();hits=0
    for rec in fit['records']:
        ci,r=rec['candidate'],rec['root'];assert (ci,r)not in seen;seen.add((ci,r))
        A,B,F=case['candidates'][ci];aa,bb=case['actions'][A],case['actions'][B]
        perms=[aa,[aa.index(i)for i in range(size)],bb,[bb.index(i)for i in range(size)]]
        q={int(k):v for k,v in rec['assigned'].items()};assert q[77]==r and len(set(q.values()))==len(q)
        assert all(0<=v<size for v in q.values())
        forced={77};todo=[77]
        for x in todo:
            for op,m in enumerate(ops):
                if x in m and m[x]in q and m[x]not in forced and perms[op][q[x]]==q[m[x]]:forced.add(m[x]);todo.append(m[x])
        assert forced==set(q);failure=rec['failure']
        if failure:
            f=failure;x,y,op=f['x'],f['y'],f['op'];assert ops[op][x]==y;z=perms[op][q[x]]
            if f['kind']=='edge':assert q[y]==f['actual']and z==f['required']and q[y]!=z
            else:assert f['kind']=='collision'and y not in q and q[f['other']]==z==f['point']
        else:
            assert set(q)==set(nodes)and all(q[y]==perms[op][q[x]]for op,m in enumerate(ops)for x,y in m.items()if x in q);hits+=1
    assert seen==set(itertools.product(range(len(case['candidates'])),range(size)))and hits==len(fit['hits']);return hits
def main():
    begin=time.monotonic();cat=json.loads((HERE/'catalogue.json').read_bytes());inp=json.loads((HERE/'inputs.json').read_bytes());rec=json.loads((HERE/'result.json').read_bytes())
    for p,h in rec['hashes'].items():assert sha(ROOT/p)==h
    assert rec['complete']and cat['orders']==[75,78,81]and cat['counts']==[3,6,15]
    assert [g['id']for g in cat['groups']]==[[n,i]for n,count in zip(cat['orders'],cat['counts'])for i in range(1,count+1)]
    rows=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];assert sum(map(len,rows.values()))==1036
    maps=old.raw(rows);trim=old.raw(rows,1);nodes=old.connected(maps);assert nodes==inp['nodes']and len(nodes)==23
    assert maps==[{int(k):v for k,v in m.items()}for m in inp['maps']]
    for ms in [maps,trim]:
        A,B=ms;assert B[A[77]]==77 and B[A[22]]==26 and B[A[26]]==40
        assert A[B[79]]==79 and A[B[13]]==31
        seq=[33]
        for _ in range(6):seq.append(A[seq[-1]])
        assert seq==[33,77,79,63,31,69,17]and [20,B[20],B[B[20]],B[B[B[20]]]]==[20,19,49,31]
    assert old.connected(trim)==nodes
    assert all({x:y for x,y in a.items()if x in nodes}=={x:y for x,y in b.items()if x in nodes}for a,b in zip(maps,trim))
    tables={tuple(g['id']):g for g in cat['groups']};inventory={tuple(r['group']):r for r in inp['inventory']};expected_cases=set();assoc=0
    for ident,g in tables.items():
        T=g['table'];e=g['identity'];n=len(T);r=inventory[ident];assert n==ident[0]
        assert all(sorted(row)==list(range(n))for row in T)and all(T[e][x]==T[x][e]==x for x in range(n))
        for a,b in itertools.product(range(n),repeat=2):assert T[T[a][b]]==[T[a][T[b][c]]for c in range(n)]
        assoc+=n**3;orders=[old.permutation_order(row)for row in T];assert orders==r['orders']
        ac=classes(T,e,[x for x,o in enumerate(orders)if o>=7]);assert {frozenset(c)for c in ac}=={frozenset(c)for c in r['Aclasses']}
        hs={tuple(sorted([e,g,T[g][g]]))for g in range(n)if orders[g]==3};hc=classes(T,e,hs,True)
        assert {frozenset(c)for c in hc}=={frozenset(tuple(h)for h in c['conjugates'])for c in r['Hclasses']}
        for H in r['Hclasses']:
            assert H['H']==list(min(tuple(x)for x in H['conjugates']))and H['normal']==(len(H['conjugates'])==1)
            if not H['normal']:expected_cases.add((ident,tuple(H['H'])))
    models=inp['models'];assert {(tuple(c['group']),tuple(c['H']))for c in models}==expected_cases and len(models)==len(expected_cases)
    for c in models:
        ident=tuple(c['group']);g=tables[ident];T=g['table'];e=g['identity'];n=len(T);actions=action(T,c);orders=inventory[ident]['orders'];expected=set()
        for cls in inventory[ident]['Aclasses']:
            A=min(cls)
            for B in range(n):
                F=T[A][B]
                if orders[B]>=4 and orders[F]==3 and any(v==i for i,v in enumerate(actions[F]))and len(old.closure(T,e,[A,B]))==n:expected.add((A,B,F))
        assert set(map(tuple,c['candidates']))==expected and len(c['candidates'])==len(expected)
    eligible=[c for c in models if c['candidates']];sourcehits=[]
    assert eligible # Otherwise the separately registered old-source path needs its audit.
    for src,case,fits in zip(inp['sources'],[eligible[0],eligible[-1]],rec['sources'],strict=True):
        assert src['group']==case['group'];chart={int(k):v for k,v in src['chart'].items()};size=len(case['points'])
        assert sorted(chart.values())==list(range(size));sm=[{int(k):v for k,v in m.items()}for m in src['maps']];snodes=old.connected(sm)
        assert set(snodes)==set(chart)
        for m,g in zip(sm,src['generators']):assert all(chart[y]==case['actions'][g][chart[x]]for x,y in m.items())
        cases=[c for c in models if c['group']==src['group']];assert len(cases)==len(fits)
        hits=sum(fitcheck(sm,snodes,c,f)for c,f in zip(cases,fits));assert hits>0;sourcehits.append(hits)
    assert len(rec['actual'])==len(models)
    actualhits=sum(fitcheck(maps,nodes,c,f)for c,f in zip(models,rec['actual']));assert actualhits==0
    survivors=[m for m in range(75,84)if any(m%n==0 and m//n>=3 for n in range(23,m+1))]
    assert rec['arithmetic_survivors']==survivors==[75,78,81]
    previous=ROOT/'experiments/catalogue72/audit.json';prev=json.loads(previous.read_bytes());assert prev['passed']and prev['conditional_state_lower_bound']==75
    audit=dict(passed=True,groups=len(tables),associativity_triples=assoc,subgroup_cases=len(models),eligible_cases=len(eligible),
        candidate_pairs=sum(len(c['candidates'])for c in models),rejected_roots=sum(len(f['records'])for f in rec['actual']),source_hits=sourcehits,
        conditional_state_lower_bound=84,trusted_classification=dict(gap=cat['gap'],smallgrp=cat['smallgrp'],orders=cat['orders'],counts=cat['counts']),
        previous_audit_sha256=sha(previous),shared_auditor_sha256=sha(oldpath),seconds=time.monotonic()-begin,
        hashes={p:sha(HERE/p)for p in ['PLAN.md','export.g','catalogue.json','run.py','check.py','inputs.json','result.json']})
    (HERE/'audit.json').write_text(json.dumps(audit,indent=2)+'\n');print(json.dumps(audit,indent=2))
if __name__=='__main__':main()
