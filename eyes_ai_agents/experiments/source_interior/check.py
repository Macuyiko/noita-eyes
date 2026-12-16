"""Independent source-policy model-diff, tiny-oracle and actual replay audit."""
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
OLDER=HERE.parent/'interior_actual_probe'
ALIGN=[[2,39,2,74,32],[6,57,8,58,33],[6,68,7,71,34]]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def physical(deck,k,row):
    q={c:i for i,c in enumerate(deck)};slots=[]
    for c in row:
        at=q[c];slots.append(at)
        for card,pos in list(q.items()):
            if card==c:q[card]=k
            elif at<k and at<pos<=k:q[card]=pos-1
            elif at>k and k<=pos<at:q[card]=pos+1
    return slots


def oracle(rows):
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            if len({p for row in rows for p in physical(deck,k,row)})<=3:return True
    return False


def first_identity_check():
    total=0;identity=0
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            p={c:i for i,c in enumerate(deck)};H=deck[k]
            for row in itertools.product(range(4),repeat=4):
                if any(a==b for a,b in zip(row,row[1:])):continue
                slots=physical(deck,k,row);sides=[i<k for i in slots];last={};predicted=[]
                for t,c in enumerate(row):
                    if t==0 and c==H:
                        predicted.append(k);last[c]=0;continue
                    states={}
                    for x,pos in p.items():
                        if x in last:
                            age=last[x]
                            if age==t-1:continue
                            states[x]=(sides[age+1],(1,age))
                        elif x==H:
                            if not t:continue
                            states[x]=(sides[0],(1,-1))
                        else:states[x]=(pos<k,(0,-abs(pos-k)))
                    side,priority=states[c]
                    radius=1+sum(other_side==side and other_priority>priority for other_side,other_priority in states.values())
                    predicted.append(k-radius if side else k+radius);last[c]=t
                assert slots==predicted
                total+=1;identity+=row[0]==H
    assert (total,identity)==(10368,2592)
    return total,identity


def validate_payload(data,raw,variant,seed):
    offset=1 if variant=='body30' else 0
    expected={'rows':[row[offset:-10] for row in raw.values()],'n':83,'cap':30 if offset else 26,
              'seed':seed,'wall':1200,'deterministic':1000,'workers':4,'alignments':[] if offset else ALIGN}
    assert data==expected and sum(map(len,data['rows']))==(937 if offset else 946)
    if offset:assert len(data['rows'][1])==92


def evaluation(fit,raw,variant):
    if not fit or not fit['key']:return {'lead':False,'reason':'NO_CANDIDATE'}
    key=fit['key'];assert sorted(key['deck'])==list(range(83))
    assert len(set(key['active']))<=(30 if variant=='body30' else 26)
    if variant=='full26':assert key['depth'] not in key['active']
    offset=1 if variant=='body30' else 0
    values=[];suffix=0
    for full,returned in zip(raw.values(),key['prefix_slots']):
        selected=physical(key['deck'],key['depth'],full[offset:])
        assert selected[:-10]==returned and set(returned)<=set(key['active'])
        suffix+=sum(p in key['active'] for p in selected[-10:]);values.append(selected)
    if not offset:assert all(values[a][s:s+n]==values[b][t:t+n] for a,s,b,t,n in ALIGN)
    return {'lead':suffix>=81,'prefix_replay':True,'training_cells':937 if offset else 946,
            'suffix_allowed_membership':suffix,'suffix_cells':90,'full_view_slot_rows':values,
            'full_view_frozen_support':all(p in key['active'] for row in values for p in row),
            'first_identity_selected':bool(offset) and all(row[0]==key['depth'] for row in values),
            'meaning_claim':False,'excluded_first_symbol_function_established':False}


def audit_result(folder,raw,variant,seed):
    r=json.loads((folder/'result.json').read_text())
    for name,h in r['hashes'].items():assert sha(folder/name)==h
    data=json.loads((folder/'input.json').read_text());validate_payload(data,raw,variant,seed)
    assert r['variant']==variant and r['parent_deadline']==1320 and r['reaped']
    assert r['capability_validated'] is False and r['exclusion_claim'] is False
    fit=r['fit']
    if fit:
        assert r['exitcode']==0 and not r['kill_requested']
        assert fit==json.loads((folder/'stdout.txt').read_text()) and fit['input_sha256']==sha(folder/'input.json')
        assert fit['workers']==4 and fit['wall_limit']==1200 and fit['deterministic_limit']==1000
        assert fit['seed']==seed and fit['ortools_version']=='9.15.6755'
        assert fit['model_counts']['selector_equalities']==(0 if variant=='body30' else 99)
        stages=[json.loads(line)['stage'] for line in (folder/'events.jsonl').read_text().splitlines()]
        assert stages==['WORKER_ENTER','BUILD_ENTER','BUILD_EXIT','SOLVE_ENTER','SOLVE_EXIT','SERIALIZE']
    else:assert r['kill_requested'] or r['exitcode']!=0
    assert r['evaluation']==evaluation(fit,raw,variant)
    return r


def reject(fn):
    try:fn()
    except (AssertionError,IndexError,KeyError):return
    raise AssertionError('bad actual body-view payload accepted')


def main():
    out=HERE/'results';index=json.loads((out/'index.json').read_text());binding=json.loads((out/'bindings.json').read_text())
    assert sha(out/'bindings.json')==index['bindings_sha256']
    for p,h in binding['current'].items():assert sha(HERE/p)==h
    for p,h in binding['prior'].items():assert sha(ROOT/p)==h
    assert sha(out/'preflight.json')==binding['preflight_sha256'] and sha(out/'views.json')==binding['views_sha256']
    assert sha(ROOT/'data/corpus.json')==binding['corpus_sha256']
    diff=json.loads((HERE/'model_derivation.json').read_text())
    old=HERE.parent/'interior_recency/model.py';assert sha(old)==diff['prior_model_sha256']
    text=old.read_text(encoding='utf-8')
    for before,after in diff['semantic_changes']:
        assert text.count(before)==1;text=text.replace(before,after)
    text=text.replace('Compact exact CP model. No downloaded implementation is executed/imported.',
                      'Source-policy optional initial identity; separate derivative of N79.')
    assert text==(HERE/'model.py').read_text(encoding='utf-8') and sha(HERE/'model.py')==diff['new_model_sha256']
    total,identity=first_identity_check()
    pre=json.loads((out/'preflight.json').read_text());assert len(pre['cases'])==32
    for c in pre['cases']:
        truth=oracle(c['rows']);assert truth==c['oracle']==bool(c['fit']['key'])
        if truth:
            k=c['fit']['key']
            for row,returned in zip(c['rows'],k['prefix_slots']):
                assert physical(k['deck'],k['depth'],row)==returned and set(returned)<=set(k['active'])
    raw=json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert list(map(len,raw.values()))==[99,103,118,102,137,124,119,120,114]
    views=json.loads((out/'views.json').read_text());assert views['canonical_cells']==1036 and views['body_cells']==1027
    prep=json.loads((OLDER/'results/preparation.json').read_text());assert sha(OLDER/'results/preparation.json')==views['preparation_sha256']
    actual=audit_result(out/'actual_body30',raw,'body30',prep['fit_seed'])
    assert sha(out/'actual_body30/result.json')==index['actual_result_sha256']
    assert index['target_lead']==actual['evaluation']['lead'] and index['actual_fits']==1
    assert index['solution_claim'] is False and index['excluded_first_symbol_function_established'] is False
    control_attempts=0
    for c in index['control_selection']:
        i=c['index'];dataset=prep['controls'][i]['raw']
        first=audit_result(out/f'control_{i}_full26',dataset,'full26',prep['fit_seed']);control_attempts+=1
        if first['evaluation']['lead']:
            assert c['first_lead']=='full26' and c['attempts']==1 and not (out/f'control_{i}_body30').exists()
        else:
            second=audit_result(out/f'control_{i}_body30',dataset,'body30',prep['fit_seed']);control_attempts+=1
            assert c['attempts']==2 and c['first_lead']==('body30' if second['evaluation']['lead'] else None)
    assert control_attempts==index['control_attempts']
    if index['target_lead']:assert [c['index'] for c in index['control_selection']]==list(range(16))
    else:assert index['control_datasets']==0 and index['control_selection']==[]
    for name,h in index['control_result_hashes'].items():assert sha(out/name/'result.json')==h
    payload=json.loads((out/'actual_body30/input.json').read_text());validate_payload(payload,raw,'body30',prep['fit_seed'])
    bad=json.loads(json.dumps(payload));bad['rows'][1].insert(0,raw['W1'][0])
    reject(lambda:validate_payload(bad,raw,'body30',prep['fit_seed']))
    bad=json.loads(json.dumps(payload));bad['alignments']=ALIGN
    reject(lambda:validate_payload(bad,raw,'body30',prep['fit_seed']))
    report={'status':'PASS','checker_sha256':sha(__file__),'index_sha256':sha(out/'index.json'),
            'independent_key_streams':total,'first_identity_cases':identity,'tiny_native_oracles':32,
            'actual_fits':1,'control_attempts':control_attempts,'target_status':index['target_status'],
            'target_lead':index['target_lead'],'actual_initial_identity_selected':actual['evaluation'].get('first_identity_selected'),
            'body_training_cells':937,'body_suffix_cells':90,'excluded_first_symbols':9,
            'real_payload_negatives':2,'solution_claim':False,'exclusion_claim':False,
            'requested_deterministic_limit':1000,
            'reported_deterministic_time':actual['fit']['deterministic_time'] if actual['fit'] else None,
            'aggregate_deterministic_ceiling_verified':bool(actual['fit'] and actual['fit']['deterministic_time']<=1000),
            'budget_scope':'Requested native parameters verified; aggregate deterministic ceiling NOTverified when reported total exceeds1000. Wall/process outcome recorded without repair.',
            'limits':'Same-agent physical/source/input/process audit; no discarded native-branch replay, global UNSAT proof or full-size recovery validation.'}
    with (out/'audit.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(json.dumps(report,sort_keys=True))


if __name__=='__main__':main()
