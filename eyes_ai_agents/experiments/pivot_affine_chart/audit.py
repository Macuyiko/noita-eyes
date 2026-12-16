import collections
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];TRAIN=[0,1,2,6,7,8];RESERVE=[3,4,5]
PAIRS=list(itertools.combinations(range(13),2));HEADS=list(itertools.combinations(range(1,13),2))


def digest(x):
    return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()


def events(rows,h,a,b):
    answer=[]
    for row in rows:
        stream=[]
        for i in range(h,len(row)):
            value=(a*row[i]+b)%83
            if value<78:
                stream.append((i,PAIRS[value]))
        answer.append(stream)
    return answer


def decode(rows,h,a,b,deck):
    out=[]
    for row in rows:
        position=[deck.index(c) for c in range(13)];ops=[]
        for eye in row[h:]:
            value=(a*eye+b)%83
            if value>=78:
                ops.append(66+value-78)
            else:
                x,y=PAIRS[value];i,j=sorted((position[x],position[y]))
                if i==0:
                    return None
                left=position.index(i);right=position.index(j);pivot=position.index(0)
                ops.append(HEADS.index((i,j)))
                position[left]=0;position[right]=i;position[pivot]=j
        out.append(ops)
    return out


def regenerate(lengths):
    rng=random.Random(647000);a=rng.randrange(1,83);b=rng.randrange(83)
    labels=[next(c for c in range(83) if (a*c+b)%83==v) for v in range(83)]
    deck=rng.sample(range(13),13);inputs=[[rng.randrange(71) for _ in range(n)] for n in lengths]
    rows=[]
    for ops in inputs:
        position=[deck.index(c) for c in range(13)];row=[]
        for code in ops:
            if code>=66:
                row.append(labels[78+code-66])
            else:
                i,j=HEADS[code];left=position.index(i);right=position.index(j);pivot=position.index(0)
                lo,hi=sorted((left,right));rank=lo*(25-lo)//2+hi-lo-1
                row.append(labels[rank]);position[left]=0;position[right]=i;position[pivot]=j
        rows.append(row)
    return a,b,labels,deck,inputs,rows


def first_failure(row,truth,h,a,b,deck):
    position=[deck.index(c) for c in range(13)];first_difference=None
    for i in range(h,len(row)):
        value=(a*row[i]+b)%83
        if value>=78:
            code=66+value-78
        else:
            x,y=PAIRS[value];lo,hi=sorted((position[x],position[y]))
            if lo==0:
                return dict(first_code_difference=first_difference,first_invalid_raw=i,
                            eye=row[i],pair=[x,y],pivot=position.index(0))
            code=HEADS.index((lo,hi))
            left=position.index(lo);right=position.index(hi);pivot=position.index(0)
            position[left]=0;position[right]=lo;position[pivot]=hi
        if code!=truth[i] and first_difference is None:
            first_difference=dict(raw=i,generated=truth[i],decoded=code)
    return dict(first_code_difference=first_difference,first_invalid_raw=None)


def audit_dataset(rows,d):
    assert digest(rows)==d['rows_sha256']
    assert [(r['h'],r['a'],r['b']) for r in d['records']]==[(h,a,b) for h in range(3) for a in range(1,83) for b in range(83)]
    counts=collections.Counter();certs=0;bindings=0;witnesses=[]
    for r in d['records']:
        ev=events(rows,r['h'],r['a'],r['b']);status=r['status'];c=r['certificate'];counts[status]+=1
        if status=='PAIR_REPEAT':
            p,i,j,pair=c['panel'],c['first'],c['last'],tuple(c['pair'])
            assert p in TRAIN
            stream=ev[p];k=next(k for k,e in enumerate(stream) if e[0]==i)
            assert stream[k]==(i,pair) and stream[k+1]==(j,pair);certs+=1
        elif status=='RESET_PIVOT_COVER':
            for x in c['firsts']:
                assert x['panel'] in TRAIN and ev[x['panel']][0]==(x['raw'],tuple(x['pair']))
            assert {x for r0 in c['firsts'] for x in r0['pair']}==set(range(13));certs+=1
        elif status=='FORK_PIVOT_COVER':
            prefix=[tuple(x) for x in c['prefix']];cover=set()
            for branch in c['branches']:
                p=branch['panel'];assert p in TRAIN
                assert [x for i,x in ev[p][:len(prefix)]]==prefix
                assert ev[p][len(prefix)]==(branch['raw'],tuple(branch['pair']))
                cover.update(branch['pair'])
            assert set(prefix[-1])<=cover;certs+=1
        else:
            assert c is None
            if 'binding_sha256' in r:
                assert digest([[pair for i,pair in ev[p]] for p in TRAIN])==r['binding_sha256'];bindings+=1
            if status=='PREFIX_INFEASIBLE':
                assert r['native_prefix']['status']=='INFEASIBLE'
            elif status=='FULL_INFEASIBLE':
                assert r['native_full']['status']=='INFEASIBLE'
            elif status=='WITNESS':
                assert r['native_full']['status'] in ('OPTIMAL','FEASIBLE')
                assert sorted(r['deck'])==list(range(13))
                assert decode([rows[p] for p in TRAIN],r['h'],r['a'],r['b'],r['deck']) is not None
                reserve=decode([rows[p] for p in RESERVE],r['h'],r['a'],r['b'],r['deck'])
                assert reserve==r['reserve_decoded']
                labels=[next(c for c in range(83) if (r['a']*c+r['b'])%83==v) for v in range(83)]
                assert digest(dict(labels=labels,deck=r['deck']))==r['key_sha256']
                witnesses.append(dict(h=r['h'],a=r['a'],b=r['b'],deck=r['deck']))
            else:
                assert status in ('UNKNOWN_NATIVE','UNKNOWN_BUDGET','UNPROCESSED_BUDGET')
    assert dict(counts)==d['status_counts']
    assert d['complete']==(not any(k.startswith(('UNKNOWN','UNPROCESSED')) for k in counts))
    assert digest(witnesses)==d['freeze_sha256'] and d['selected_key']==(witnesses[0] if witnesses else None)
    framings=[]
    for h in range(3):
        cc=collections.Counter(r['status'] for r in d['records'] if r['h']==h)
        framings.append(dict(h=h,counts=dict(cc),complete=not any(k.startswith(('UNKNOWN','UNPROCESSED')) for k in cc)))
    return dict(configs=len(d['records']),raw_certificates=certs,native_input_bindings=bindings,
                witnesses=len(witnesses),complete=d['complete'],status_counts=dict(counts),framings=framings)


def equivalences():
    colex=sorted(PAIRS,key=lambda p:(p[1],p[0]))
    for i,(a,b) in enumerate(colex):
        assert PAIRS.index((12-b,12-a))==77-i
    assert {(77-i)%83 for i in range(78,83)}==set(range(78,83))
    cases=0
    for n in range(3,14):
        for i,j in itertools.combinations(range(1,n),2):
            before=list(range(n));reverse=before[:]
            reverse[0],reverse[i],reverse[j]=before[j],before[0],before[i]
            mirrored=[before[0]]+before[:0:-1];mi,mj=n-j,n-i
            mirrored[0],mirrored[mi],mirrored[mj]=mirrored[mi],mirrored[mj],mirrored[0]
            assert mirrored==[reverse[0]]+reverse[:0:-1];cases+=1
    return cases


def main():
    result=json.loads((HERE/'result.json').read_bytes())
    for path,h in result['hashes'].items():
        assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==h
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];raw=[full[p] for p in NAMES]
    assert sum(map(len,raw))==1036
    src=json.loads((HERE/'source.json').read_bytes())
    a,b,labels,deck,inputs,rows=regenerate(list(map(len,raw)))
    assert (a,b,labels,deck,inputs,rows)==(src['a'],src['b'],src['labels'],src['deck'],src['inputs'],src['rows'])
    assert digest(rows)==src['source_sha256'] and digest(inputs)==src['input_sha256']
    assert digest(dict(a=a,b=b,labels=labels,deck=deck))==src['key_sha256']
    control=json.loads((HERE/'control.json').read_bytes());control_check=audit_dataset(rows,control)
    truth=next(r for r in control['records'] if (r['h'],r['a'],r['b'])==(0,a,b))
    selected=next((r for r in control['records'] if r['status']=='WITNESS'),None)
    gate=control['complete'] and truth['status']=='WITNESS' and selected is not None
    if gate:
        gate=selected['h']==0 and selected['reserve_decoded']==[inputs[p] for p in RESERVE]
    assert bool(gate)==result['gate_pass']==result['actual_admitted']
    target_check=audit_dataset(raw,json.loads((HERE/'target.json').read_bytes())) if gate else None
    ambiguity=None
    if selected is not None and (selected['h'],selected['a'],selected['b'])==(0,a,b):
        found=selected['deck']
        true_train=decode([rows[p] for p in TRAIN],0,a,b,deck)
        found_train=decode([rows[p] for p in TRAIN],0,a,b,found)
        assert true_train==[inputs[p] for p in TRAIN] and found_train is not None
        code_map=collections.defaultdict(set)
        for rr,ss in zip(true_train,found_train):
            for x,y in zip(rr,ss):
                code_map[x].add(y)
        ambiguity=dict(post_evaluation_diagnostic=True,chart=dict(a=a,b=b),
                       source_sha256=src['source_sha256'],original_deck=deck,first_witness_deck=found,
                       differing_positions=[i for i,(x,y) in enumerate(zip(deck,found)) if x!=y],
                       original_train_codes=true_train,first_witness_train_codes=found_train,
                       matching_train_codes=sum(x==y for rr,ss in zip(true_train,found_train) for x,y in zip(rr,ss)),
                       train_code_count=sum(map(len,true_train)),
                       generating_train_codes_used=len(code_map),
                       global_code_renaming_conflicts=[dict(generating=x,decoded=sorted(y)) for x,y in sorted(code_map.items()) if len(y)>1],
                       reserve_failures=[dict(panel=NAMES[p],**first_failure(rows[p],inputs[p],0,a,b,found)) for p in RESERVE],
                       all_compatible_keys_enumerated=False)
        (HERE/'ambiguity.json').write_text(json.dumps(ambiguity,indent=2)+'\n',encoding='utf-8')
    report=dict(status='PASS',control=control_check,target=target_check,
                independent_source_moves=1036,fixed_orientation_conjugacy_cases=equivalences(),
                selected_control_key_reserve_exact=bool(selected is not None and selected['h']==0 and selected['reserve_decoded']==[inputs[p] for p in RESERVE]),
                ambiguity_certificate_sha256=hashlib.sha256((HERE/'ambiguity.json').read_bytes()).hexdigest() if ambiguity else None,
                large_native_infeasibilities_independently_proved=False,
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
