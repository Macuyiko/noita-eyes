import hashlib
import itertools as it
import json
import random
import time
from collections import Counter
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def step(deck,h,d,s):
    out=deck[:];j=(h+d)%len(deck);out[h],out[j]=out[j],out[h]
    return out[-s:]+out[:-s]if s else out


def encrypt(words,key,param):
    n,d,s,k=param;rows=[];trace=[]
    for word in words:
        deck=key[:];row=[];trace.append(deck[:])
        for h in word:
            assert 0<=h<k;row.append(deck[h]);deck=step(deck,h,d,s);trace.append(deck[:])
        rows.append(row)
    return rows,digest(trace)


def finite(start):
    reports=[];total=0;outliers=0
    for n in [3,5,7,9,11]:
        roots=[list(range(n)),random.Random(875000+n).sample(range(n),n)];count=0;nonuniform=0;groups=0
        for mask in range(1<<n):
            read=[h for h in range(n)if mask>>h&1]
            if len(read)<3 or any((h+1)%n in read for h in read):continue
            for s in range(n):
                d=(1-s)%n
                for key in roots:
                    for first in it.combinations(read,3):
                        labels={key[h]for h in first};states=[step(key,h,d,s)for h in first]
                        second=set.intersection(*[{deck[h]for h in read}for deck in states])
                        for c in second:
                            qs=[deck.index(c)for deck in states];assert len(set(qs))==1
                            after=[step(deck,q,d,s)for deck,q in zip(states,qs)]
                            third=set.intersection(*[{deck[h]for h in read}for deck in after])-labels-{c}
                            groups+=1
                            for g in third:
                                heads=[deck.index(g)for deck in after];hist=Counter(heads);count+=1
                                assert max(hist.values())>=2
                                if len(hist)>1:
                                    nonuniform+=1;common=next(h for h,num in hist.items()if num==2)
                                    other=next(h for h,num in hist.items()if num==1)
                                    assert(common-other)%n in {d,2*d%n}
            if time.monotonic()-start>30:raise RuntimeError('Finite guard30s')
        total+=count;outliers+=nonuniform
        reports.append(dict(n=n,roots=roots,common_second_groups=groups,third_cases=count,one_outlier_cases=nonuniform))
    return dict(cases=reports,total_third_cases=total,total_outlier_cases=outliers)


def controls():
    cases=[dict(tag='sharp',parameter=[9,8,2,9],read_set=[0,2,6],key=list(range(9)),
                words=[[6,0,2],[2,0,0],[0,0,0]],expected=[[6,7,5],[2,7,5],[0,7,5]]),
           dict(tag='violated_initial_label_exclusion',parameter=[11,9,3,11],read_set=[0,2,4,6,8],key=list(range(11)),
                words=[[0,6,4],[2,6,8],[4,6,6]],expected=[[0,3,0],[2,3,0],[4,3,0]])]
    for case in cases:
        n,d,s,k=case['parameter'];read=set(case['read_set']);assert not read&{(h+d+s)%n for h in read}
        assert all(h in read for w in case['words']for h in w)
        rows,trace=encrypt(case['words'],case['key'],case['parameter']);assert rows==case['expected']
        case.update(ciphertext=rows,trace_sha256=trace)
    assert len({w[2]for w in cases[0]['words']})==2
    assert len({w[2]for w in cases[1]['words']})==3
    return cases


def root_from(firstheads,firstlabels,slot5):
    assigned=dict(zip(firstheads,firstlabels));assert len(assigned)==9
    assert 1 not in assigned and slot5 not in assigned
    assigned[1]=66;assigned[slot5]=5;assert len(set(assigned.values()))==11
    available=iter(c for c in range(83)if c not in assigned.values())
    return[assigned[q]if q in assigned else next(available)for q in range(83)]


def witnesses(names,rows):
    first=[r[0]for r in rows];expected=[r[:3]for r in rows];result=[]
    scenarios=[('all_equal',None)]+[('outlier_'+name,i)for i,name in enumerate(names)]
    for tag,outlier in scenarios:
        if outlier is None:
            firstheads=[0,2,3,5,6,7,8,9,10];slot5=4;third=[20]*9
        else:
            rest=iter([0,2,3,4,5,6,7,8]);firstheads=[34 if i==outlier else next(rest)for i in range(9)]
            slot5=67;third=[17 if i==outlier else 0 for i in range(9)]
        key=root_from(firstheads,first,slot5);words=[[h,9,g]for h,g in zip(firstheads,third)]
        actual,trace=encrypt(words,key,(83,33,8,37));assert actual==expected
        assert sorted(key)==list(range(83))
        result.append(dict(tag=tag,outlier_panel=outlier,parameter=[83,33,8,37],read_set=list(range(37)),
            key=key,words=words,ciphertext=actual,trace_sha256=trace,key_sha256=digest(key),words_sha256=digest(words)))
    return result


def full_diagnostic(rows,witness):
    n,d,s,k=witness['parameter'];panels=[];checked=0;bad=0
    for row in rows:
        deck=witness['key'][:];first_bad=None;violations=0;prefix=[]
        for t,c in enumerate(row):
            h=deck.index(c);checked+=1
            if t<3:prefix.append(h)
            if h>=k:
                violations+=1
                if first_bad is None:first_bad=dict(raw_position=t,head=h)
            # After failure this is unrestricted, counterfactual inverse replay.
            deck=step(deck,h,d,s)
        panels.append(dict(first_bad=first_bad,violations=violations,opening_heads=prefix));bad+=violations
    assert checked==1036 and[panel['opening_heads']for panel in panels]==witness['words']
    return dict(tag=witness['tag'],cells_checked=checked,violations=bad,full_compatible=bad==0,panels=panels)


def main():
    start=time.monotonic();corpus=ROOT/'data/corpus.json'
    assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    raw=json.loads(corpus.read_bytes());names=raw['names'];rows=[raw['full'][name]for name in names]
    assert sum(map(len,rows))==1036
    assert len({r[0]for r in rows})==9 and all(r[1:3]==[66,5]for r in rows)
    assert 5 not in {r[0]for r in rows}
    finite_result=finite(start);control_result=controls();fits=witnesses(names,rows)
    frozen=HERE/'opening_witnesses.json';frozen.write_text(json.dumps(dict(names=names,fitted_cells=27,witnesses=fits),indent=2)+'\n')
    frozen_hash=sha(frozen)
    diagnostics=[full_diagnostic(rows,w)for w in fits]
    assert sha(frozen)==frozen_hash
    result=dict(status='PASS',finite=finite_result,controls=control_result,actual_cells_loaded=1036,
        conditional_bound=dict(raw_position=2,minimum_equal_head_group=8,maximum_outliers=1),
        opening_witnesses_sha256=frozen_hash,opening_witnesses_count=len(fits),fitted_cells_per_witness=27,
        tails_used_for_selection=False,native_solver=False,full_diagnostics=diagnostics,
        seconds=time.monotonic()-start,hashes={str(p.relative_to(ROOT)):sha(p)for p in
            [corpus,HERE/'PLAN.md',HERE/'THEOREM.md',HERE/'run.py',frozen]})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(dict(finite_cases=finite_result['total_third_cases'],sharp_cases=finite_result['total_outlier_cases'],
        witnesses=len(fits),full_compatible=[r['tag']for r in diagnostics if r['full_compatible']],seconds=result['seconds']))


if __name__=='__main__':main()
