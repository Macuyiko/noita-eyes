import hashlib,itertools as it,json,random,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def step(deck,h,d,s):
    out=deck[:];j=(h+d)%len(out);out[h],out[j]=out[j],out[h]
    return out[-s:]+out[:-s]if s else out


def prefix_state(prefix,n,d,s):
    deck=list(range(n));heads=[]
    for c in prefix:
        h=deck.index(c);heads.append(h);deck=step(deck,h,d,s)
    return[deck.index(c)for c in range(n)],heads


def finite(start):
    reports=[]
    for n in [3,4,5]:
        prefixes=[p for length in range(n-1)for p in it.permutations(range(n),length)]
        pairs=0;comparisons=0;inverted=0;unequal_clocks=0
        for d,s in it.product(range(n),repeat=2):
            cache={p:prefix_state(p,n,d,s)[0]for p in prefixes}
            for A in prefixes:
                for B in prefixes:
                    seen=set(A)|set(B);fresh=[c for c in range(n)if c not in seen]
                    if len(fresh)<2:continue
                    pairs+=1
                    shared=set(A)&set(B);inv=[c for c in A if c in shared]!=[c for c in B if c in shared]
                    for a,b in it.permutations(fresh,2):
                        left=(cache[A][a]-len(A)*s)%n;right=(cache[B][b]-len(B)*s)%n
                        assert left!=right,(n,d,s,A,B,a,b,left)
                        comparisons+=1;inverted+=inv;unequal_clocks+=len(A)!=len(B)
                if time.monotonic()-start>30:raise RuntimeError('Finite30s guard')
        reports.append(dict(n=n,prefixes=len(prefixes),D_S_pairs=n*n,eligible_prefix_pairs=pairs,
            target_inequalities=comparisons,inverted_shared_order_inequalities=inverted,unequal_clock_inequalities=unequal_clocks))
        print('FINITE',reports[-1],flush=True)
    return reports


def controls():
    result=[]
    cases=[dict(tag='internal_repeat',parameter=[9,8,2],read_set=[0,2,6],words=[[6,0,0,2],[2,0,2,2]],
                expected=[[6,7,6,4],[2,7,6,5]],times=[3,3]),
           dict(tag='target_union_old',parameter=[5,1,0],read_set=[0,2],words=[[0,0],[2,0]],
                expected=[[0,1],[2,0]],times=[1,1])]
    for case in cases:
        n,d,s=case['parameter'];read=set(case['read_set']);rows=[];targets=[]
        assert not read&{(h+d+s)%n for h in read}
        for word,t in zip(case['words'],case['times']):
            deck=list(range(n));row=[]
            for h in word:assert h in read;row.append(deck[h]);deck=step(deck,h,d,s)
            rows.append(row);targets.append((word[t]-t*s)%n)
        assert rows==case['expected']and targets[0]==targets[1]
        assert all(a!=b for row in rows for a,b in zip(row,row[1:]))
        result.append(dict(**case,ciphertext=rows,stationary_target_heads=targets))
    partner=[2,1,2,3,3];P=[4,1,2,3,0];words=[[0,4],[1,4,0]];times=[1,2];rows=[];stationary=[]
    inverse=[P.index(x)for x in range(5)]
    for word,t in zip(words,times):
        deck=list(range(5));row=[]
        for h in word:
            row.append(deck[h]);j=partner[h];deck[h],deck[j]=deck[j],deck[h]
            updated=[None]*5
            for q,c in enumerate(deck):updated[P[q]]=c
            deck=updated
        rows.append(row);x=word[t]
        for _ in range(t):x=inverse[x]
        stationary.append(x)
    assert rows==[[0,2],[1,0,3]]and stationary==[0,0]
    assert any(P[partner[x]]!=partner[P[x]]for x in range(5))
    result.append(dict(tag='noncommuting_general_partner_shuffle',partner=partner,post_pushforward=P,
        words=words,ciphertext=rows,times=times,stationary_target_heads=stationary))
    return result


def candidates(row):
    seen=set();out=[]
    for t,c in enumerate(row):
        if c in seen:return out,t
        out.append((t,c,set(seen)));seen.add(c)
    return out,None


def derive(rows):
    prepared=[candidates(row)for row in rows];rules=[]
    for left,right in it.combinations(range(len(rows)),2):
        for t,a,TA in prepared[left][0]:
            for u,b,TB in prepared[right][0]:
                if a==b or a in TB or b in TA:continue
                shared=TA&TB
                inverted=[c for c in rows[left][:t]if c in shared]!=[c for c in rows[right][:u]if c in shared]
                rules.append(dict(left=left,right=right,left_raw=t,right_raw=u,clock_difference=t-u,
                    target_labels=[a,b],union_seen=sorted(TA|TB),shared_order_inverted=inverted))
    return dict(rules=rules,first_internal_repeats=[r[1]for r in prepared])


def signature(proof):return[(r['left'],r['right'],r['left_raw'],r['right_raw'])for r in proof['rules']]


def main():
    start=time.monotonic();local=finite(start);boundary=controls()
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());rows=[raw['full'][name]for name in raw['names']];assert sum(map(len,rows))==1036
    proof=derive(rows);coords=signature(proof);oldpath=ROOT/'experiments/fresh_output_invariant/result.json'
    old=json.loads(oldpath.read_bytes());same={(r['left'],r['right'],r['left_raw'])for r in proof['rules']if r['left_raw']==r['right_raw']}
    prior={(r['left'],r['right'],r['raw_position'])for r in old['actual']['inequalities']};assert prior<=same
    renames=[]
    for seed in range(878000,878016):
        perm=random.Random(seed).sample(range(83),83);changed=derive([[perm[c]for c in row]for row in rows])
        assert signature(changed)==coords
        renames.append(dict(seed=seed,permutation_sha256=digest(perm),coordinates_sha256=digest(coords)))
    result=dict(status='PASS',finite=local,boundary_controls=boundary,actual=proof,actual_cells_loaded=1036,
        total_constraints=len(coords),same_time_constraints=len(same),old_same_time_constraints=len(prior),
        unequal_clock_constraints=sum(r['left_raw']!=r['right_raw']for r in proof['rules']),
        inverted_shared_order_constraints=sum(r['shared_order_inverted']for r in proof['rules']),
        renaming_controls=renames,native_fit=False,universal_no_double_assumed=False,plaintext_equalities_assumed=False,
        seconds=time.monotonic()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in
            [corpus,oldpath,HERE/'PLAN.md',HERE/'THEOREM.md',HERE/'run.py']})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:result[k]for k in ['total_constraints','same_time_constraints','unequal_clock_constraints','inverted_shared_order_constraints','seconds']})


if __name__=='__main__':main()
