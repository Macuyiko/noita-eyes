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


def move(x,h,d,s,n):
    partner=(h+d)%n
    if x==h:x=partner
    elif x==partner:x=h
    return(x+s)%n


def position_encrypt(words,key,param):
    n,d,s,k=param;rows=[];trace=[]
    for word in words:
        loc=[key.index(c)for c in range(n)];row=[];trace.append(key[:])
        for h in word:
            assert 0<=h<k;row.append(loc.index(h));loc=[move(x,h,d,s,n)for x in loc]
            trace.append([loc.index(q)for q in range(n)])
        rows.append(row)
    return rows,digest(trace)


def finite(result):
    reports=[];total=0;total_out=0
    for case in result['cases']:
        n=case['n'];count=0;outliers=0;groups=0
        assert case['roots']==[list(range(n)),random.Random(875000+n).sample(range(n),n)]
        for mask in range(1,1<<n):
            shift=((mask<<1)&((1<<n)-1))|(mask>>(n-1))
            if mask&shift:continue
            read=[h for h in range(n)if mask>>h&1]
            if len(read)<3:continue
            for s in range(n):
                d=(1-s)%n
                for key in case['roots']:
                    loc=[key.index(c)for c in range(n)]
                    for first in it.combinations(read,3):
                        initial={key[h]for h in first}
                        states=[[move(x,h,d,s,n)for x in loc]for h in first]
                        for c in range(n):
                            q=[state[c]for state in states]
                            if not all(mask>>x&1 for x in q):continue
                            groups+=1;assert len(set(q))==1
                            for g in range(n):
                                if g==c or g in initial:continue
                                heads=[move(state[g],h,d,s,n)for state,h in zip(states,q)]
                                if not all(mask>>h&1 for h in heads):continue
                                count+=1;hist=Counter(heads);assert max(hist.values())>=2
                                if len(hist)>1:
                                    outliers+=1;common=next(h for h,number in hist.items()if number==2)
                                    exception=next(h for h,number in hist.items()if number==1)
                                    assert(common-exception)%n in {d,2*d%n}
        assert (groups,count,outliers)==(case['common_second_groups'],case['third_cases'],case['one_outlier_cases'])
        total+=count;total_out+=outliers;reports.append(dict(n=n,third_cases=count,one_outlier_cases=outliers))
    assert total==result['total_third_cases']==69370 and total_out==result['total_outlier_cases']==9892
    return reports


def stationary_diagnostic(rows,key,param):
    n,d,s,k=param;panels=[];checked=0;violations=0
    for row in rows:
        slots=key[:];loc=[slots.index(c)for c in range(n)];clock=0;bad=None;count=0;opening=[]
        for t,c in enumerate(row):
            x=loc[c];h=(x+clock)%n;checked+=1
            if t<3:opening.append(h)
            if h>=k:
                count+=1
                if bad is None:bad=dict(raw_position=t,head=h)
            y=(x+d)%n;other=slots[y];slots[x],slots[y]=slots[y],slots[x];loc[c],loc[other]=y,x;clock=(clock+s)%n
        violations+=count;panels.append(dict(first_bad=bad,violations=count,opening_heads=opening))
    return dict(cells_checked=checked,violations=violations,full_compatible=violations==0,panels=panels)


def main():
    start=time.monotonic();result=json.loads((HERE/'result.json').read_bytes())
    for path,value in result['hashes'].items():assert sha(ROOT/path)==value,path
    cases=finite(result['finite'])
    for control in result['controls']:
        n,d,s,k=control['parameter'];read=set(control['read_set'])
        assert not read&{(h+d+s)%n for h in read}
        assert all(h in read for word in control['words']for h in word)
        rows,trace=position_encrypt(control['words'],control['key'],control['parameter'])
        assert rows==control['expected']==control['ciphertext']and trace==control['trace_sha256']
    positive,negative=result['controls']
    assert len({word[2]for word in positive['words']})==2
    assert len({word[2]for word in negative['words']})==3
    assert negative['ciphertext'][0][2]in{row[0]for row in negative['ciphertext']}
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());names=raw['names'];actual=[raw['full'][name]for name in names]
    assert sum(map(len,actual))==result['actual_cells_loaded']==1036
    frozen=json.loads((HERE/'opening_witnesses.json').read_bytes());witnesses=frozen['witnesses']
    assert sha(HERE/'opening_witnesses.json')==result['opening_witnesses_sha256']
    assert len(witnesses)==result['opening_witnesses_count']==10 and frozen['fitted_cells']==27
    assert [w['tag']for w in witnesses]==['all_equal']+['outlier_'+name for name in names]
    replay=[]
    for index,w in enumerate(witnesses):
        assert w['parameter']==[83,33,8,37]and w['read_set']==list(range(37))
        assert sorted(w['key'])==list(range(83))and digest(w['key'])==w['key_sha256']and digest(w['words'])==w['words_sha256']
        if index==0:
            expected_first=[0,2,3,5,6,7,8,9,10];expected_third=[20]*9;slot5=4
            assert w['outlier_panel']is None
        else:
            j=index-1;rest=iter([0,2,3,4,5,6,7,8]);expected_first=[34 if row==j else next(rest)for row in range(9)]
            expected_third=[17 if row==j else 0 for row in range(9)];slot5=67
            assert w['outlier_panel']==j
        assert w['words']==[[a,9,g]for a,g in zip(expected_first,expected_third)]
        assert w['key'][1]==66 and w['key'][slot5]==5
        for h,row in zip(expected_first,actual):assert w['key'][h]==row[0]
        assigned=set(expected_first)|{1,slot5}
        assert [w['key'][q]for q in range(83)if q not in assigned]==sorted(set(range(83))-{w['key'][q]for q in assigned})
        rows,trace=position_encrypt(w['words'],w['key'],w['parameter'])
        assert rows==w['ciphertext']==[r[:3]for r in actual]and trace==w['trace_sha256']
        diag=stationary_diagnostic(actual,w['key'],w['parameter'])
        assert dict(tag=w['tag'],**diag)==result['full_diagnostics'][index]
        assert diag['cells_checked']==1036 and not diag['full_compatible']
        assert all(p['first_bad']['raw_position']==3 for p in diag['panels'])
        replay.append(dict(tag=w['tag'],opening_cells_matched=27,all_panels_first_failure_raw3=True))
    unforced=sum(any(w['words'][a][2]!=w['words'][b][2]for w in witnesses)for a,b in it.combinations(range(9),2))
    assert unforced==36
    assert not result['tails_used_for_selection']and not result['native_solver']
    audit=dict(status='PASS',finite=cases,third_cases=69370,sharp_outlier_cases=9892,opening_witnesses=replay,
        pairwise_equalities_not_forced_by_opening=unforced,full_compatible_witnesses=0,
        all_cells_checked_per_witness=1036,seconds=time.monotonic()-start,
        hashes={str(p.relative_to(ROOT)):sha(p)for p in[HERE/'check.py',HERE/'result.json',HERE/'RESULTS.md']})
    target=HERE/'audit.json'
    if target.exists():
        old=json.loads(target.read_bytes());assert {k:v for k,v in old.items()if k!='seconds'}=={k:v for k,v in audit.items()if k!='seconds'}
        audit=old
    else:target.write_text(json.dumps(audit,indent=2)+'\n')
    print(json.dumps(audit,indent=2))


if __name__=='__main__':main()
