import collections
import hashlib
import importlib.util
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
DEPENDENCY=ROOT/'experiments/pivot_affine_chart/audit.py'
spec=importlib.util.spec_from_file_location('independent_chart_auditor',DEPENDENCY)
B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)


def source(seed,lengths,matched=False):
    rng=random.Random(seed);a=rng.randrange(1,83);b=rng.randrange(83)
    labels=[next(c for c in range(83) if (a*c+b)%83==v) for v in range(83)]
    deck=rng.sample(range(13),13);inputs=[]
    for n in lengths:
        ops=[]
        while len(ops)<n:
            code=rng.randrange(71)
            if matched and ops and code>=66 and code==ops[-1]:
                continue
            ops.append(code)
        inputs.append(ops)
    rows=[]
    for ops in inputs:
        pos=[deck.index(c) for c in range(13)];row=[]
        for code in ops:
            if code>=66:
                row.append(labels[78+code-66]);continue
            i,j=B.HEADS[code];left=pos.index(i);right=pos.index(j);pivot=pos.index(0)
            lo,hi=sorted((left,right));row.append(labels[lo*(25-lo)//2+hi-lo-1])
            pos[left]=0;pos[right]=i;pos[pivot]=j
        rows.append(row)
    return dict(seed=seed,a=a,b=b,labels=labels,deck=deck,inputs=inputs,rows=rows,
                source_sha256=B.digest(rows),input_sha256=B.digest(inputs),
                key_sha256=B.digest(dict(a=a,b=b,labels=labels,deck=deck)))


def dataset(rows,d):
    assert B.digest(rows)==d['rows_sha256']
    assert [(r['a'],r['b']) for r in d['records']]==[(a,b) for a in range(1,83) for b in range(83)]
    counts=collections.Counter();certificates=bindings=keys=0;frozen=[];survivors=[]
    for r in d['records']:
        status=r['status'];counts[status]+=1;cert=r['certificate']
        ev=B.events(rows,0,r['a'],r['b'])
        if status=='PAIR_REPEAT':
            p,i,j=cert['panel'],cert['first'],cert['last'];pair=tuple(cert['pair']);assert p in B.TRAIN
            k=next(k for k,e in enumerate(ev[p]) if e[0]==i)
            assert ev[p][k]==(i,pair) and ev[p][k+1]==(j,pair);certificates+=1
        elif status=='RESET_PIVOT_COVER':
            for x in cert['firsts']:
                assert x['panel'] in B.TRAIN and ev[x['panel']][0]==(x['raw'],tuple(x['pair']))
            assert {x for y in cert['firsts'] for x in y['pair']}==set(range(13));certificates+=1
        elif status=='FORK_PIVOT_COVER':
            prefix=[tuple(p) for p in cert['prefix']];cover=set()
            for branch in cert['branches']:
                p=branch['panel'];assert p in B.TRAIN
                assert [pair for i,pair in ev[p][:len(prefix)]]==prefix
                assert ev[p][len(prefix)]==(branch['raw'],tuple(branch['pair']))
                cover.update(branch['pair'])
            assert set(prefix[-1])<=cover;certificates+=1
        else:
            assert cert is None
        if 'binding_sha256' in r:
            assert B.digest([[pair for raw,pair in ev[p]] for p in B.TRAIN])==r['binding_sha256'];bindings+=1
        if status=='PREFIX_INFEASIBLE':
            assert r['native_prefix']['status']=='INFEASIBLE'
        if 'key_enumeration' in r:
            enum=r['key_enumeration'];decks=enum['decks']
            assert B.digest(decks)==enum['freeze_sha256'] and len({tuple(x) for x in decks})==len(decks)
            assert enum['complete']==bool(enum['solves'] and enum['solves'][-1]['status']=='INFEASIBLE')
            assert len(decks)==sum(s['status'] in ('OPTIMAL','FEASIBLE') for s in enum['solves'])
            if not decks:
                assert status==('FULL_INFEASIBLE' if enum['complete'] else 'UNKNOWN_ENUM')
            else:
                frozen.append(dict(a=r['a'],b=r['b'],decks=decks));valid=0
                assert len(r['frozen_key_decodes'])==len(decks)
                for deck,saved in zip(decks,r['frozen_key_decodes']):
                    assert sorted(deck)==list(range(13)) and saved['deck']==deck
                    train=B.decode([rows[p] for p in B.TRAIN],0,r['a'],r['b'],deck)
                    reserve=B.decode([rows[p] for p in B.RESERVE],0,r['a'],r['b'],deck)
                    assert train is not None and saved['train']==train and saved['reserve']==reserve
                    labels=[next(c for c in range(83) if (r['a']*c+r['b'])%83==v) for v in range(83)]
                    assert B.digest(dict(labels=labels,deck=deck))==saved['key_sha256'];keys+=1
                    if reserve is not None:
                        valid+=1;survivors.append(dict(a=r['a'],b=r['b'],deck=deck,
                                                      full_decoded=B.decode(rows,0,r['a'],r['b'],deck)))
                expected=('WITNESS_COMPLETE' if enum['complete'] else 'WITNESS_INCOMPLETE') if valid else (
                    'RESERVE_REJECTED' if enum['complete'] else 'UNKNOWN_ENUM')
                assert status==expected
    assert dict(counts)==d['status_counts'] and frozen is not None
    assert B.digest(frozen)==d['freeze_sha256'] and survivors==d['survivors']
    assert d['complete']==(not any(k.startswith(('UNKNOWN','UNPROCESSED')) or k=='WITNESS_INCOMPLETE' for k in counts))
    return dict(configs=6806,raw_certificates=certificates,native_bindings=bindings,
                physically_replayed_keys=keys,complete=d['complete'],surviving_keys=len(survivors),counts=dict(counts))


def check_hashes(d):
    for name,h in d['hashes'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h


def completion(rows,name):
    path=HERE/f'{name}_finish_result.json'
    if not path.exists():
        return None
    meta=json.loads(path.read_bytes());check_hashes(meta)
    base=json.loads((HERE/f'{name}.json').read_bytes())
    final=json.loads((HERE/f'{name}_finished.json').read_bytes())
    request=json.loads((HERE/f'{name}_finish_request.json').read_bytes())
    eligible=[(r['a'],r['b']) for r in base['records'] if r['status'] in ('UNPROCESSED_BUDGET','UNKNOWN_BUDGET')]
    assert request['eligible']==[list(x) for x in eligible]
    assert request['base_sha256']==hashlib.sha256((HERE/f'{name}.json').read_bytes()).hexdigest()
    changed={tuple(x) for x in meta['changed']};assert changed<=set(eligible)
    newly_frozen=[]
    for old,new in zip(base['records'],final['records']):
        key=old['a'],old['b'];assert key==(new['a'],new['b'])
        if key not in changed:
            assert old==new
        else:
            assert key in eligible and old['certificate']==new['certificate']
            if old['status']=='UNKNOWN_BUDGET':
                assert old['native_prefix']==new['native_prefix'] and 'key_enumeration' not in old
            if new.get('key_enumeration',{}).get('decks'):
                newly_frozen.append(dict(a=new['a'],b=new['b'],decks=new['key_enumeration']['decks']))
    assert B.digest(newly_frozen)==meta['new_candidate_freeze_sha256']
    summary=dataset(rows,final)
    assert summary['counts']==meta['status_counts'] and summary['complete']==meta['complete']
    summary.update(added_configurations=len(changed),additional_seconds=meta['additional_seconds'],
                   completion_receipt_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    return summary


def main():
    result=json.loads((HERE/'result.json').read_bytes());check_hashes(result)
    full=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];raw=[full[n] for n in B.NAMES]
    assert sum(map(len,raw))==1036
    src=source(649000,list(map(len,raw)))
    assert src==json.loads((HERE/'source.json').read_bytes())
    control=json.loads((HERE/'control.json').read_bytes());cc=dataset(src['rows'],control)
    truth=any((k['a'],k['b'],k['deck'])==(src['a'],src['b'],src['deck']) for k in control['survivors'])
    gate=control['complete'] and truth and all(k['full_decoded']==src['inputs'] for k in control['survivors'])
    assert bool(gate)==result['gate_pass']==result['actual_admitted']
    target=dataset(raw,json.loads((HERE/'target.json').read_bytes())) if gate else None
    target_finished=completion(raw,'target') if gate else None
    matched=None;matched_finished=None
    if (HERE/'matched_result.json').exists():
        extra=json.loads((HERE/'matched_result.json').read_bytes());check_hashes(extra)
        src2=source(649001,list(map(len,raw)),True)
        assert src2==json.loads((HERE/'matched_source.json').read_bytes())
        assert all(x!=y for row in src2['rows'] for x,y in zip(row,row[1:]))
        dd=json.loads((HERE/'matched_control.json').read_bytes());matched=dataset(src2['rows'],dd)
        truth2=any((k['a'],k['b'],k['deck'])==(src2['a'],src2['b'],src2['deck']) for k in dd['survivors'])
        passed=dd['complete'] and truth2 and all(k['full_decoded']==src2['inputs'] for k in dd['survivors'])
        assert bool(passed)==extra['recovery_pass'] and extra['post_admission']
        matched['recovery_pass']=bool(passed)
        matched_finished=completion(src2['rows'],'matched_control')
        if matched_finished:
            final=json.loads((HERE/'matched_control_finished.json').read_bytes())
            truth3=any((k['a'],k['b'],k['deck'])==(src2['a'],src2['b'],src2['deck']) for k in final['survivors'])
            matched_finished['recovery_pass']=bool(final['complete'] and truth3 and all(k['full_decoded']==src2['inputs'] for k in final['survivors']))
    report=dict(status='PASS',control=cc,target=target,target_completion=target_finished,
                post_admission_matched_control=matched,matched_control_completion=matched_finished,
                independent_source_moves=1036*(2 if matched else 1),
                large_native_infeasibilities_independently_proved=False,
                independent_chart_audit_sha256=hashlib.sha256(DEPENDENCY.read_bytes()).hexdigest(),
                receipt_sha256=hashlib.sha256((HERE/'result.json').read_bytes()).hexdigest(),
                audit_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (HERE/'audit.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8');print(json.dumps(report),flush=True)


if __name__=='__main__':
    main()
