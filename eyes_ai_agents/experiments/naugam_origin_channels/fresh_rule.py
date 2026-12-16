import hashlib
import itertools as it
import json
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def invariant(A,B,seen):
    return all(a==b or seen>>a&1 or seen>>b&1 for a,b in zip(A,B))


def local_checks(start):
    reports=[]
    for n in [3,4]:
        A=list(range(n));perms=list(it.permutations(range(n)));maps=list(it.product(range(n),repeat=n))
        states=0;heads=0;transitions=0;postchecks=0
        for B in perms:
            for seen in range(1<<n):
                if not invariant(A,B,seen):continue
                states+=1
                for hA in range(n):
                    if seen>>A[hA]&1:continue
                    for hB in range(n):
                        if seen>>B[hB]&1:continue
                        heads+=1;a,b=A[hA],B[hB]
                        if a!=b:assert hA!=hB
                        marked=seen|(1<<a)|(1<<b)
                        for partner in maps:
                            afterA=A[:];afterB=list(B)
                            afterA[hA],afterA[partner[hA]]=afterA[partner[hA]],afterA[hA]
                            afterB[hB],afterB[partner[hB]]=afterB[partner[hB]],afterB[hB]
                            transitions+=1;assert invariant(afterA,afterB,marked)
                            for order in perms:
                                postA=[afterA[q]for q in order];postB=[afterB[q]for q in order]
                                assert invariant(postA,postB,marked);postchecks+=1
                if time.monotonic()-start>30:raise RuntimeError('Local validation30s guard')
        reports.append(dict(n=n,valid_seen_states=states,fresh_head_pairs=heads,partner_maps=len(maps),
            shared_post_permutations=len(perms),swap_transitions=transitions,post_checks=postchecks))
        print('LOCAL',reports[-1],flush=True)
    return reports


def step(deck,h,d,s):
    out=deck[:];j=(h+d)%len(out);out[h],out[j]=out[j],out[h]
    return out[-s:]+out[:-s]if s else out


def control():
    n,d,s=9,8,2;read={0,2,6};words=[[6,0,0,2],[2,0,2,2]];rows=[];traces=[]
    assert not read&{(h+d+s)%n for h in read}
    for word in words:
        deck=list(range(n));row=[];trace=[deck[:]]
        for h in word:
            assert h in read;row.append(deck[h]);deck=step(deck,h,d,s);trace.append(deck[:])
        rows.append(row);traces.append(trace)
    assert rows==[[6,7,6,4],[2,7,6,5]]
    assert all(a!=b for row in rows for a,b in zip(row,row[1:]))
    seen=set(rows[0][:3])|set(rows[1][:3]);assert seen=={2,6,7}
    assert rows[0][3]!=rows[1][3]and not seen&{rows[0][3],rows[1][3]}
    assert words[0][3]==words[1][3]==2
    return dict(parameter=[n,d,s],read_set=sorted(read),key=list(range(n)),words=words,
        ciphertext=rows,traces=traces,first_reused_position=2,invalid_extension_position=3)


def extract(rows,names):
    certificates=[];inequalities=[]
    for left,right in it.combinations(range(len(rows)),2):
        A,B=rows[left],rows[right];seen=set();positions=[];frontier=None
        for t,(a,b)in enumerate(zip(A,B)):
            repeated=sorted({c for c in [a,b]if c in seen})
            if repeated:
                frontier=dict(raw_position=t,outputs=[a,b],repeated_labels=repeated);break
            if a!=b:
                positions.append(t);inequalities.append(dict(left=left,right=right,raw_position=t,outputs=[a,b]))
            seen.update([a,b])
        end=frontier['raw_position']if frontier else min(len(A),len(B))
        certificates.append(dict(left=left,right=right,left_name=names[left],right_name=names[right],
            proved_interval=[0,end],inequality_positions=positions,frontier=frontier,
            left_prefix=A[:end],right_prefix=B[:end],seen_at_frontier=sorted(seen)))
    return dict(certificates=certificates,inequalities=inequalities)


def signature(record):
    return dict(inequalities=[(c['left'],c['right'],c['raw_position'])for c in record['inequalities']],
        frontiers=[(c['left'],c['right'],c['proved_interval'])for c in record['certificates']])


def main():
    start=time.monotonic();local=local_checks(start);boundary=control()
    corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());names=raw['names'];rows=[raw['full'][name]for name in names]
    assert sum(map(len,rows))==1036
    actual=extract(rows,names);base=signature(actual);renames=[]
    for seed in range(876000,876016):
        perm=random.Random(seed).sample(range(83),83)
        renamed=extract([[perm[c]for c in row]for row in rows],names)
        assert signature(renamed)==base
        renames.append(dict(seed=seed,permutation_sha256=digest(perm),signature_sha256=digest(signature(renamed))))
    triples={(c['left'],c['right'],c['raw_position'])for c in actual['inequalities']}
    assert all((a,b,t)in triples for a in range(3)for b in range(3,9)for t in [3,4,5])
    result=dict(status='PASS',local=local,negative_boundary_control=boundary,actual_cells_loaded=1036,
        coordinate_convention='raw0-based/header-inclusive/half-open',actual=actual,renaming_controls=renames,
        derived_head_inequalities=len(actual['inequalities']),native_fit=False,
        universal_no_double_assumed=False,plaintext_equalities_assumed=False,seconds=time.monotonic()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[corpus,HERE/'PLAN.md',HERE/'THEOREM.md',HERE/'run.py']})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print('ACTUAL',len(actual['inequalities']),'inequalities; frontier range',
        min(c['proved_interval'][1]for c in actual['certificates']),max(c['proved_interval'][1]for c in actual['certificates']),
        'seconds',result['seconds'],flush=True)


if __name__=='__main__':main()
