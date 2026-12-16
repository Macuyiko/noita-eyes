"""Independent conditional-oracle, partial-input, physical and ambiguity audit."""
import collections
import hashlib
import itertools
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def physical(deck,k,row,states=False):
    q={c:i for i,c in enumerate(deck)};out=[];history=[]
    for c in row:
        selected=q[c]
        if selected==k:return None
        out.append(selected)
        for x,p in list(q.items()):
            if x==c:q[x]=k
            elif selected<k and selected<p<=k:q[x]=p-1
            elif selected>k and k<=p<selected:q[x]=p+1
        if states:history.append(dict(q))
    return (out,history) if states else out


def oracle(rows,H,left):
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            if deck[k]!=H or (left is not None and set(deck[:k])!=set(left)):continue
            values=[physical(deck,k,row) for row in rows]
            if all(v is not None for v in values) and len({x for row in values for x in row})<=2:return True
    return False


def source_cases(binding):
    out={}
    for name,paths in binding['case_sources'].items():
        for p,h in paths.items():assert sha(ROOT/p)==h
        truth_path=next(p for p in paths if p.endswith('truth.json') or '/aligned_interior/results/plant_' in p)
        input_path=next(p for p in paths if p.endswith('input.json'))
        result_path=next(p for p in paths if p.endswith('result.json'))
        truth=json.loads((ROOT/truth_path).read_text());old=json.loads((ROOT/input_path).read_text());baseline=json.loads((ROOT/result_path).read_text())['fit']
        assert baseline['status']=='UNKNOWN' and baseline['key'] is None
        key=truth['key'];deck=key['deck'][::-1] if key['depth']>41 else key['deck']
        k=82-key['depth'] if key['depth']>41 else key['depth']
        assert old['rows']==[row[:len(part)] for row,part in zip(truth['rows'],old['rows'])]
        out[name]={'truth':truth,'old':old,'H':deck[k],'left':sorted(deck[:k]),'baseline':baseline}
    assert list(out)==['N80plant0','N81plant1','N81plant2','N81plant3']
    return out


def validate_payload(d,c,mode):
    expected={'rows':c['old']['rows'],'n':83,'cap':26,'alignments':c['old'].get('alignments',[]),
              'seed':c['old']['seed'],'H':c['H'],'left':c['left'] if mode=='HB' else None,
              'wall':600,'workers':1,'baseline_proto_sha256':c['baseline']['model_proto_text_sha256']}
    assert d==expected and set(d)==set(expected)
    assert len(set(x for row in d['rows'] for x in row))==83
    if mode=='HB':assert d['left']==sorted(d['left'])


def evaluation(fit,c,mode):
    if not fit or not fit['key']:return {'completion_gate':False,'reason':'NO_CANDIDATE'}
    key=fit['key'];truth=c['truth']['key']
    assert sorted(key['deck'])==list(range(83)) and len(set(key['active']))<=26 and key['depth'] not in key['active']
    assert key['deck'][key['depth']]==c['H']
    if mode=='HB':assert set(key['deck'][:key['depth']])==set(c['left'])
    true_case=c['truth'];prefix=True;suffix=0;tail_total=0;correct=[0,0];suffix_correct=[0,0];all_slots=[]
    for row,want,trained,returned in zip(true_case['rows'],true_case['slots'],c['old']['rows'],key['prefix_slots']):
        got=physical(key['deck'],key['depth'],row);assert got is not None
        n=len(trained);prefix &= got[:n]==returned and set(returned)<=set(key['active'])
        suffix+=sum(x in key['active'] for x in got[n:]);tail_total+=len(row)-n;all_slots.append(got)
        for gauge in [0,1]:
            expected=[82-x if gauge else x for x in want]
            correct[gauge]+=sum(a==b for a,b in zip(got[:n],expected[:n]))
            suffix_correct[gauge]+=sum(a==b for a,b in zip(got[n:],expected[n:]))
    equal=all(all_slots[a][s:s+n]==all_slots[b][t:t+n] for a,s,b,t,n in c['old'].get('alignments',[]))
    exact=(key['deck']==truth['deck'] and key['depth']==truth['depth']) or (key['deck']==truth['deck'][::-1] and key['depth']==82-truth['depth'])
    total=sum(map(len,c['old']['rows']))
    return {'completion_gate':bool(exact and prefix and equal and max(correct)==total and suffix>=.9*tail_total),
            'exact_order_depth_mod_reflection':exact,'prefix_replay':bool(prefix),'selector_equalities':bool(equal),
            'prefix_slot_correct_by_gauge':correct,'prefix_total':total,'suffix_slot_correct_by_gauge':suffix_correct,
            'suffix_membership':suffix,'suffix_total':tail_total,
            'full_frozen_support':all(x in key['active'] for row in all_slots for x in row),
            'compatibility_only':not exact,'meaning_claim':False}


def ambiguity(c):
    path=HERE/'results/ambiguity.json';a=json.loads(path.read_text())
    assert sha(ROOT/'experiments/aligned_interior/results/plant_1.json')==a['source_sha256']
    assert sha(HERE/'results/N81plant1_HB/result.json')==a['returned_fit_sha256']
    truth=c['truth'];first=a['original_key'];second=a['alternative_key']
    assert first==truth['key'] and second==json.loads((HERE/'results/N81plant1_HB/result.json').read_text())['fit']['key']
    assert first['active']==second['active'] and len(first['active'])==26 and {0,82}<=set(first['active'])
    assert first['depth']==second['depth']==34 and a['swapped_initial_positions']==[77,78]
    changed=list(first['deck']);changed[77],changed[78]=changed[78],changed[77];assert changed==second['deck']
    pair=[first['deck'][77],first['deck'][78]];assert pair==a['swapped_raw_cards']
    char={slot:i for i,slot in enumerate(first['letter_slots'])};alternative=[];changes=0
    for row,record in zip(truth['rows'],a['records']):
        one,state1=physical(first['deck'],34,row,True);two,state2=physical(second['deck'],34,row,True)
        assert one==record['original_slots'] and two==record['alternative_slots']
        assert set(one)<=set(first['active']) and set(two)<=set(first['active'])
        first_hit=next(i for i,x in enumerate(row) if x in pair)
        diff=[i for i,(x,y) in enumerate(zip(one,two)) if x!=y]
        assert diff==record['changed_positions']==[first_hit] and first_hit<len(row)-10
        assert all(state1[t]==state2[t] for t in range(first_hit,len(row)))
        alternative.append([char[x] for x in two]);changes+=len(diff)
    assert alternative==a['alternative_plaintext_ids'] and changes==a['changed_plaintext_cells']==9
    align=c['old']['alignments'];adj={(i,t):[] for i,row in enumerate(truth['rows']) for t in range(len(row))}
    for x,s,y,t,n in align:
        for j in range(n):adj[x,s+j].append((y,t+j));adj[y,t+j].append((x,s+j))
    seen=set();components=0
    for root in adj:
        if root in seen:continue
        components+=1;queue=[root];seen.add(root);values=[];original_values=[]
        while queue:
            v=queue.pop();values.append(alternative[v[0]][v[1]]);original_values.append(truth['plain'][v[0]][v[1]])
            for w in adj[v]:
                if w not in seen:seen.add(w);queue.append(w)
        assert len(set(values))==len(set(original_values))==1
    assert components==a['component_count']==937
    assert a['equal_IID_copy_likelihood']=={'numerator':1,'denominator_base':26,'denominator_exponent':937}
    return {'adjacent_swapped_positions':[77,78],'same_H_banks_active_alphabet':True,'full_compatible_cells':1036,
            'changed_training_cells':9,'same_correct_suffix_slots':90,'IID_graph_components':components,
            'likelihood_scope':'Idealized IID/component-copy law without conditioning on the fixed private plant seed; mechanical constraints alone not unique.'}


def reject(fn):
    try:fn()
    except (AssertionError,IndexError,KeyError):return
    raise AssertionError('bad payload accepted')


def main():
    out=HERE/'results';index=json.loads((out/'index.json').read_text());binding=json.loads((out/'bindings.json').read_text())
    assert sha(out/'bindings.json')==index['bindings_sha256']
    for p,h in binding['current'].items():assert sha(HERE/p)==h
    assert sha(ROOT/'experiments/interior_recency/model.py')==binding['prior_kernel_sha256']
    assert sha(ROOT/'data/corpus.json')==binding['corpus_sha256']
    assert sum(map(len,json.loads((ROOT/'data/corpus.json').read_text())['full'].values()))==1036
    for name in ['preflight','budget']:assert sha(out/(name+'.json'))==binding[name+'_sha256']
    cases=source_cases(binding);pre=json.loads((out/'preflight.json').read_text())
    assert len(pre['tiny_cases'])==64 and len(pre['full_fixed_truth'])==8
    for case in pre['tiny_cases']:
        result=oracle(case['rows'],case['H'],case['left'])
        assert result==case['oracle']==bool(case['fit']['key'])
        if result:
            k=case['fit']['key'];assert k['deck'][k['depth']]==case['H']
            if case['left'] is not None:assert set(k['deck'][:k['depth']])==set(case['left'])
            for row,returned in zip(case['rows'],k['prefix_slots']):assert physical(k['deck'],k['depth'],row)==returned and set(returned)<=set(k['active'])
    for fixed in pre['full_fixed_truth']:
        c=cases[fixed['name']];key=fixed['fit']['key'];truth=c['truth']['key']
        deck=truth['deck'][::-1] if truth['depth']>41 else truth['deck'];k=82-truth['depth'] if truth['depth']>41 else truth['depth']
        assert key['deck']==deck and key['depth']==k and fixed['fit']['baseline_proto_sha256']==c['baseline']['model_proto_text_sha256']
        for row,returned in zip(c['old']['rows'],key['prefix_slots']):assert physical(deck,k,row)==returned
    budget=json.loads((out/'budget.json').read_text());assert budget['status']=='PASS'
    assert budget['records'][0]['deadline']==0 and not budget['records'][0]['process_launched']
    for b in budget['records'][1:]:assert b['deadline'] in [1,7] and b['reaped'] and b['kill_exitcode']==0 and b['root_absent'] and b['leaf_absent']
    assert budget['normal']['exitcode']==0 and budget['normal']['stdout'].strip()=='1'
    records=[];gates={'H':[],'HB':[]}
    assert set(index['result_hashes'])=={name+'_'+mode for name in cases for mode in ['H','HB']}
    for name,h in index['result_hashes'].items():
        case_name,mode=name.rsplit('_',1);c=cases[case_name];folder=out/name
        assert sha(folder/'result.json')==h;r=json.loads((folder/'result.json').read_text())
        for p,value in r['hashes'].items():assert sha(folder/p)==value
        data=json.loads((folder/'input.json').read_text());validate_payload(data,c,mode)
        assert r['reaped'] and r['parent_deadline']==660 and r['actual_target_fit'] is False and r['full_key_information_supplied'] is False
        fit=r['fit']
        if fit:
            assert fit==json.loads((folder/'stdout.txt').read_text()) and r['exitcode']==0 and not r['kill_requested']
            assert fit['input_sha256']==sha(folder/'input.json') and fit['baseline_proto_sha256']==c['baseline']['model_proto_text_sha256']
            assert fit['workers']==1 and fit['wall_limit']==600 and fit['deterministic_limit'] is None
            assert fit['seed']==data['seed'] and fit['ortools_version']=='9.15.6755'
            assert 'max_deterministic_time' not in fit['parameters']
            stages=[json.loads(line)['stage'] for line in (folder/'events.jsonl').read_text().splitlines()]
            assert stages==['WORKER_ENTER','BUILD_ENTER','BUILD_EXIT','SOLVE_ENTER','SOLVE_EXIT','SERIALIZE']
        else:assert r['kill_requested'] or r['exitcode']!=0
        expected=evaluation(fit,c,mode);assert expected==r['evaluation'];gates[mode].append(expected['completion_gate'])
        records.append({'case':case_name,'mode':mode,'status':fit['status'] if fit else 'UNKNOWN_OR_ERROR',
                        'exact':expected.get('exact_order_depth_mod_reflection'),'gate':expected['completion_gate'],
                        'elapsed':r['elapsed']})
    assert index['H_all4_completion_gate']==all(gates['H']) and index['HB_all4_completion_gate']==all(gates['HB'])
    first=out/'N81plant1_HB/input.json';data=json.loads(first.read_text());c=cases['N81plant1']
    bad=json.loads(json.dumps(data));bad['rows'][0].append(c['truth']['rows'][0][len(data['rows'][0])])
    reject(lambda:validate_payload(bad,c,'HB'))
    bad=json.loads(json.dumps(data));bad['initial_deck']=c['truth']['key']['deck']
    reject(lambda:validate_payload(bad,c,'HB'))
    witness=ambiguity(c)
    assert index['actual_target_fits']==0 and index['solution_claim'] is False and index['information_is_supplied']
    report={'status':'PASS','checker_sha256':sha(__file__),'index_sha256':sha(out/'index.json'),
            'conditional_tiny_oracles':64,'full_fixed_truth_replays':8,'unknown_order_attempts':8,'records':records,
            'H_gate':index['H_all4_completion_gate'],'HB_gate':index['HB_all4_completion_gate'],
            'ambiguity_witness':witness,'real_input_negatives':2,'actual_target_fits':0,'solution_claim':False,
            'limitations':'Previously exposed cases; partial-oracle H/Bgiven. Same-agent physical/artifact audit, not native-branch/global-proof or blind/full Noita recovery.'}
    with (out/'audit.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(json.dumps(report,sort_keys=True))


if __name__=='__main__':main()
