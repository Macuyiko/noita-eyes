import hashlib
import itertools as it
import json
import math
import random
import time
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def swap_position(x,h,partner):
    if x==h:return partner
    if x==partner:return h
    return x


def local_check(case):
    n=case['n'];states=0;headpairs=0;transitions=0;postchecks=0
    for B in it.permutations(range(n)):
        locB=[B.index(c)for c in range(n)]
        for seen in range(1<<n):
            oldfresh=[c for c in range(n)if not(seen>>c&1)]
            # Equivalent collision condition, expressed through card locations.
            if any(a!=b and a==locB[b]for a in oldfresh for b in oldfresh):continue
            states+=1
            for a in oldfresh:
                for b in oldfresh:
                    hA=a;hB=locB[b];headpairs+=1
                    if a!=b:assert hA!=hB
                    marked=seen|(1<<a)|(1<<b);fresh=[c for c in range(n)if not(marked>>c&1)]
                    choices=[(p,p)for p in range(n)]if hA==hB else list(it.product(range(n),repeat=2))
                    extensions=n**(n-(1 if hA==hB else 2))
                    for partnerA,partnerB in choices:
                        whereA={c:swap_position(c,hA,partnerA)for c in fresh}
                        whereB={c:swap_position(locB[c],hB,partnerB)for c in fresh}
                        assert all(whereA[c]!=whereB[d]for c in fresh for d in fresh if c!=d)
                        # Common bijective post-permutation preserves collisions.
                        transitions+=extensions;postchecks+=extensions*math.factorial(n)
    assert(states,headpairs,transitions,postchecks)==(case['valid_seen_states'],case['fresh_head_pairs'],case['swap_transitions'],case['post_checks'])
    return dict(n=n,valid_seen_states=states,fresh_head_pairs=headpairs,swap_transitions=transitions,post_checks=postchecks)


def independent_extract(rows):
    result=[];frontiers=[]
    for a,b in it.combinations(range(len(rows)),2):
        A,B=rows[a],rows[b];stop=min(len(A),len(B))
        for t in range(stop):
            previous=set(A[:t])|set(B[:t])
            if A[t]in previous or B[t]in previous:stop=t;break
        for t in range(stop):
            if A[t]!=B[t]:result.append((a,b,t))
        frontiers.append((a,b,[0,stop]))
    return result,frontiers


def main():
    start=time.monotonic();record=json.loads((HERE/'result.json').read_bytes())
    for path,value in record['hashes'].items():assert sha(ROOT/path)==value,path
    local=[local_check(case)for case in record['local']]
    assert sum(c['post_checks']for c in local)==3647454
    ctrl=record['negative_boundary_control'];n,d,s=ctrl['parameter'];read=set(ctrl['read_set'])
    assert not read&{(h+d+s)%n for h in read};rows=[];traces=[]
    for word in ctrl['words']:
        loc=list(range(n));trace=[list(range(n))];row=[]
        for h in word:
            assert h in read;row.append(loc.index(h))
            loc=[(swap_position(x,h,(h+d)%n)+s)%n for x in loc]
            trace.append([loc.index(q)for q in range(n)])
        rows.append(row);traces.append(trace)
    assert rows==ctrl['ciphertext']==[[6,7,6,4],[2,7,6,5]]and traces==ctrl['traces']
    assert all(a!=b for row in rows for a,b in zip(row,row[1:]))
    before=set(rows[0][:3])|set(rows[1][:3]);assert not before&{4,5}
    assert ctrl['words'][0][3]==ctrl['words'][1][3]and rows[0][3]!=rows[1][3]
    inequalities,frontier=independent_extract(rows);assert inequalities==[(0,1,0)]and frontier==[(0,1,[0,2])]
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());actual=[raw['full'][n]for n in raw['names']]
    assert sum(map(len,actual))==record['actual_cells_loaded']==1036
    inequalities,frontiers=independent_extract(actual)
    reported=[(x['left'],x['right'],x['raw_position'])for x in record['actual']['inequalities']]
    assert inequalities==reported and len(inequalities)==record['derived_head_inequalities']==131
    for certificate,(a,b,interval)in zip(record['actual']['certificates'],frontiers):
        assert (certificate['left'],certificate['right'],certificate['proved_interval'])==(a,b,interval)
        end=interval[1];assert certificate['left_prefix']==actual[a][:end]and certificate['right_prefix']==actual[b][:end]
        assert certificate['seen_at_frontier']==sorted(set(actual[a][:end])|set(actual[b][:end]))
        assert certificate['frontier']['raw_position']==end
        repeated=sorted({c for c in [actual[a][end],actual[b][end]]if c in certificate['seen_at_frontier']})
        assert certificate['frontier']['repeated_labels']==repeated and repeated
    for control in record['renaming_controls']:
        perm=random.Random(control['seed']).sample(range(83),83)
        assert digest(perm)==control['permutation_sha256']
        changed,ends=independent_extract([[perm[c]for c in row]for row in actual])
        assert changed==inequalities and ends==frontiers
    assert len(record['renaming_controls'])==16 and not record['native_fit']
    assert not record['universal_no_double_assumed']and not record['plaintext_equalities_assumed']
    assert sum(t>0 for a,b,t in inequalities)==95
    assert all((a,b,t)in inequalities for a in range(3)for b in range(3,9)for t in [3,4,5])
    audit=dict(status='PASS',local=local,total_post_checks=3647454,derived_inequalities=131,noninitial_inequalities=95,
        counterexample_blocks_extension_past_reuse=True,renaming_controls=16,native_fit=False,
        seconds=time.monotonic()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'check.py',HERE/'result.json',HERE/'RESULTS.md']})
    path=HERE/'audit.json'
    if path.exists():
        frozen=json.loads(path.read_bytes());assert {k:v for k,v in frozen.items()if k!='seconds'}=={k:v for k,v in audit.items()if k!='seconds'}
        audit=frozen
    else:path.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
