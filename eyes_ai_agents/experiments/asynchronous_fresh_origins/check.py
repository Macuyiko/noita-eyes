import hashlib,itertools as it,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def stationary(prefix,n,d):
    slots=list(range(n));loc=list(range(n));heads=[]
    for c in prefix:
        h=loc[c];heads.append(h);j=(h+d)%n;other=slots[j]
        slots[h],slots[j]=slots[j],slots[h];loc[c],loc[other]=j,h
    return loc,heads


def origin(x,marked,n,d):
    seen=set()
    while x in marked:
        if x in seen:return None
        seen.add(x);x=(x+d)%n
    return x


def finite(case):
    n=case['n'];prefixes=[p for k in range(n-1)for p in it.permutations(range(n),k)]
    pairs=0;comparisons=0;inverted=0;unequal=0;basins=0
    for d in range(n):
        cache={p:stationary(p,n,d)for p in prefixes}
        for A in prefixes:
            for B in prefixes:
                T=set(A)|set(B);fresh=set(range(n))-T
                if len(fresh)<2:continue
                pairs+=n # all S have exactly this stationary evolution
                for p in [A,B]:
                    loc,heads=cache[p];assert set(heads)<=T
                    for c in fresh:
                        assert origin(loc[c],T,n,d)==c,(n,d,A,B,c,loc[c]);basins+=1
                shared=set(A)&set(B);inv=[x for x in A if x in shared]!=[x for x in B if x in shared]
                for a,b in it.permutations(fresh,2):
                    assert cache[A][0][a]!=cache[B][0][b]
                    comparisons+=n;inverted+=n*inv;unequal+=n*(len(A)!=len(B))
    assert (pairs,comparisons,inverted,unequal)==(case['eligible_prefix_pairs'],case['target_inequalities'],case['inverted_shared_order_inequalities'],case['unequal_clock_inequalities'])
    return dict(n=n,target_inequalities=comparisons,origin_basin_memberships=basins,
        inverted_shared_order_inequalities=inverted,unequal_clock_inequalities=unequal)


def control_check(ctrl):
    if 'parameter'in ctrl:
        n,d,s=ctrl['parameter'];rows=[];heads=[]
        for word,t in zip(ctrl['words'],ctrl['times']):
            loc=list(range(n));row=[]
            for h in word:
                row.append(loc.index(h));partner=(h+d)%n
                loc=[((partner if x==h else h if x==partner else x)+s)%n for x in loc]
            rows.append(row);heads.append((word[t]-t*s)%n)
        assert rows==ctrl['expected']==ctrl['ciphertext']and heads==ctrl['stationary_target_heads']
        read=set(ctrl['read_set']);assert not read&{(h+d+s)%n for h in read}
        assert all(h in read for word in ctrl['words']for h in word)
    else:
        f=ctrl['partner'];P=ctrl['post_pushforward'];n=len(f);rows=[];heads=[];inverse=[P.index(q)for q in range(n)]
        for word,t in zip(ctrl['words'],ctrl['times']):
            loc=list(range(n));row=[]
            for h in word:
                row.append(loc.index(h));partner=f[h]
                loc=[P[partner if x==h else h if x==partner else x]for x in loc]
            rows.append(row);h=word[t]
            for _ in range(t):h=inverse[h]
            heads.append(h)
        assert rows==ctrl['ciphertext']==[[0,2],[1,0,3]]and heads==ctrl['stationary_target_heads']
        assert any(P[f[x]]!=f[P[x]]for x in range(n))
    assert heads[0]==heads[1]
    assert all(a!=b for row in rows for a,b in zip(row,row[1:]))
    times=ctrl['times'];past=[row[:t]for row,t in zip(rows,times)];targets=[row[t]for row,t in zip(rows,times)]
    assert targets[0]!=targets[1]
    if ctrl['tag']=='internal_repeat':assert any(len(set(p))!=len(p)for p in past)
    elif ctrl['tag']=='target_union_old':
        assert all(len(set(p))==len(p)for p in past)
        assert all(c not in p for c,p in zip(targets,past))
        assert set(targets)&(set(past[0])|set(past[1]))
    else:
        assert all(len(set(p))==len(p)for p in past)
        assert not set(targets)&(set(past[0])|set(past[1]))
    return ctrl['tag']


def extract(rows):
    coords=[]
    for a,b in it.combinations(range(len(rows)),2):
        A,B=rows[a],rows[b]
        for t,c in enumerate(A):
            TA=set(A[:t])
            if len(TA)!=t:continue
            for u,d in enumerate(B):
                TB=set(B[:u]);T=TA|TB
                if len(TB)!=u or c==d or c in T or d in T:continue
                coords.append((a,b,t,u))
    return coords


def main():
    start=time.monotonic();result=json.loads((HERE/'result.json').read_bytes())
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    local=[finite(case)for case in result['finite']];controls=[control_check(c)for c in result['boundary_controls']]
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());rows=[raw['full'][name]for name in raw['names']]
    assert sum(map(len,rows))==result['actual_cells_loaded']==1036
    coords=extract(rows);reported=[(r['left'],r['right'],r['left_raw'],r['right_raw'])for r in result['actual']['rules']]
    assert coords==reported and len(coords)==result['total_constraints']==2416
    same={(a,b,t)for a,b,t,u in coords if t==u};assert len(same)==result['same_time_constraints']==187
    old=json.loads((ROOT/'experiments/fresh_output_invariant/result.json').read_bytes())
    assert {(r['left'],r['right'],r['raw_position'])for r in old['actual']['inequalities']}<=same
    for r in result['actual']['rules']:
        a,b,t,u=r['left'],r['right'],r['left_raw'],r['right_raw'];TA=set(rows[a][:t]);TB=set(rows[b][:u]);shared=TA&TB
        assert r['clock_difference']==t-u and r['union_seen']==sorted(TA|TB)
        assert r['target_labels']==[rows[a][t],rows[b][u]]
        assert r['shared_order_inverted']==([c for c in rows[a][:t]if c in shared]!=[c for c in rows[b][:u]if c in shared])
    for control in result['renaming_controls']:
        perm=random.Random(control['seed']).sample(range(83),83);assert digest(perm)==control['permutation_sha256']
        assert extract([[perm[c]for c in row]for row in rows])==coords
    assert len(result['renaming_controls'])==16 and not result['native_fit']
    assert not result['universal_no_double_assumed']and not result['plaintext_equalities_assumed']
    audit=dict(status='PASS',finite=local,boundary_controls=controls,total_constraints=2416,same_time=187,unequal_clock=2229,
        inverted_shared_order_constraints=123,renaming_controls=16,native_fit=False,seconds=time.monotonic()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'check.py',HERE/'result.json',HERE/'RESULTS.md']})
    target=HERE/'audit.json'
    if target.exists():
        old=json.loads(target.read_bytes());assert {k:v for k,v in old.items()if k!='seconds'}=={k:v for k,v in audit.items()if k!='seconds'}
        audit=old
    else:target.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
