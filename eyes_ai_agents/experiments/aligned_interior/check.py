"""Independent N81 cell-graph, physical-position, exact-oracle and input audit."""
import collections
import hashlib
import itertools
import json
import random
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
LENGTHS=[99,103,118,102,137,124,119,120,114]
ALIGN=[(2,39,2,74,32),(6,57,8,58,33),(6,68,7,71,34)]


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(role,i):return int.from_bytes(hashlib.sha256(f'N81|20261030|{role}|{i}'.encode()).digest()[:8],'big')


def copied(base,align):
    adjacency={(a,t):[] for a,row in enumerate(base) for t in range(len(row))}
    for a,s,b,t,n in align:
        for j in range(n):
            x,y=(a,s+j),(b,t+j);adjacency[x].append(y);adjacency[y].append(x)
    assignment={}
    for root in adjacency:
        if root in assignment:continue
        seen={root};todo=[root]
        while todo:
            for v in adjacency[todo.pop()]:
                if v not in seen:seen.add(v);todo.append(v)
        first=min(seen);value=base[first[0]][first[1]]
        for x in seen:assignment[x]=value
    return [[assignment[a,t] for t in range(len(row))] for a,row in enumerate(base)]


def physical(deck,k,row):
    positions={c:i for i,c in enumerate(deck)};out=[]
    for c in row:
        selected=positions[c]
        if selected==k:return None
        out.append(selected)
        for x,p in list(positions.items()):
            if x==c:positions[x]=k
            elif selected<k and selected<p<=k:positions[x]-=1
            elif selected>k and k<=p<selected:positions[x]+=1
    return out


def oracle(rows,align):
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            values=[physical(deck,k,row) for row in rows]
            if any(v is None for v in values):continue
            if len({i for row in values for i in row})>2:continue
            if all(values[a][s:s+n]==values[b][t:t+n] for a,s,b,t,n in align):return True
    return False


def validate_payload(payload,case,mode):
    assert set(payload)=={'rows','n','cap','seed','wall','deterministic','alignments'}
    assert payload=={'rows':[r[:-10] for r in case['rows']],'n':83,'cap':26,
                     'seed':seed('fit',case['index'])&0x7fffffff,'wall':600,'deterministic':300,
                     'alignments':[list(a) for a in ALIGN] if mode=='aligned' else []}
    assert sum(map(len,payload['rows']))==946
    for a,s,b,t,n in payload['alignments']:
        assert s+n<=len(payload['rows'][a]) and t+n<=len(payload['rows'][b])


def gate(fit,case,mode):
    key=fit['key']
    if key is None:return False,None
    real=case['key'];mirror=real['depth']>41
    expected_deck=real['deck'][::-1] if mirror else real['deck']
    expected_depth=82-real['depth'] if mirror else real['depth']
    exact=key['deck']==expected_deck and key['depth']==expected_depth
    assert sorted(key['deck'])==list(range(83))
    assert len(set(key['active']))<=26 and key['depth'] not in key['active']
    correct=0;suffix=0;values=[];prefix=True
    for raw,truth,returned in zip(case['rows'],case['slots'],key['prefix_slots']):
        selected=physical(key['deck'],key['depth'],raw)
        if selected is None:return False,None
        values.append(selected);prefix &= selected[:-10]==returned and set(returned)<=set(key['active'])
        want=[82-i if mirror else i for i in truth]
        correct+=sum(a==b for a,b in zip(selected[:-10],want[:-10]))
        suffix+=sum(i in key['active'] for i in selected[-10:])
    equal=all(values[a][s:s+n]==values[b][t:t+n] for a,s,b,t,n in ALIGN)
    evaluation={'exact_key_mod_reflection':exact,'prefix_replay':prefix,'prefix_slot_correct':correct,
                'prefix_total':946,'suffix_membership':suffix,'suffix_total':90,'assumed_equalities':equal}
    return bool(exact and prefix and correct==946 and suffix>=81 and (equal or mode=='ablation')),evaluation


def reject(function):
    try:function()
    except (AssertionError,IndexError,KeyError):return
    raise AssertionError('real damaged payload accepted')


def main():
    out=HERE/'results';index=json.loads((out/'index.json').read_text())
    bindings=json.loads((out/'bindings.json').read_text())
    assert sha(out/'bindings.json')==index['bindings_sha256']
    for p,h in bindings['current'].items():assert sha(HERE/p)==h
    for p,h in bindings['prior'].items():assert sha(ROOT/p)==h
    assert sha(ROOT/'data/corpus.json')==bindings['corpus']
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert list(map(len,corpus.values()))==LENGTHS and sum(map(len,corpus.values()))==1036
    assert sha(out/'preflight.json')==bindings['preflight']
    pre=json.loads((out/'preflight.json').read_text())
    assert len(pre['cases'])==32 and [c['index'] for c in pre['cases']]==list(range(32))
    for c in pre['cases']:
        decision=oracle(c['rows'],pre['alignments'])
        assert decision==c['oracle']==bool(c['key'])
        if c['key']:
            k=c['key'];values=[physical(k['deck'],k['depth'],row) for row in c['rows']]
            assert values==k['slots'] and all(v and set(v)<=set(k['active']) for v in values)
            assert all(values[a][s:s+n]==values[b][t:t+n] for a,s,b,t,n in pre['alignments'])
    cases=[]
    for i in range(4):
        p=out/f'plant_{i}.json';assert sha(p)==index['plant_hashes'][str(i)]
        c=json.loads(p.read_text());cases.append(c)
        rng=random.Random(seed('plant',i));k=rng.randrange(1,82);deck=rng.sample(range(83),83)
        active=[0,82]+rng.sample([j for j in range(1,82) if j!=k],24);mapping=rng.sample(active,26)
        base=[[rng.randrange(26) for _ in range(n)] for n in LENGTHS]
        key={'deck':deck,'depth':k,'active':sorted(active),'letter_slots':mapping}
        assert key==c['key'] and digest(key)==c['key_sha256']
        assert base==c['base_plain'] and copied(base,ALIGN)==c['plain']
        assert list(map(len,c['rows']))==LENGTHS and digest(c['rows'])==c['raw_sha256']
        for raw,plain,slots in zip(c['rows'],c['plain'],c['slots']):
            assert slots==[mapping[x] for x in plain]
            assert physical(deck,k,raw)==slots
        for a,s,b,t,n in ALIGN:
            assert c['slots'][a][s:s+n]==c['slots'][b][t:t+n]
            x,y=c['rows'][a][s:s+n],c['rows'][b][t:t+n]
            assert all((x[i]==x[j])==(y[i]==y[j]) for i in range(n) for j in range(n))
    records=[];aligned_gates=[]
    for name,h in index['result_hashes'].items():
        mode,number=name.split('_');i=int(number);case=cases[i];folder=out/name
        assert sha(folder/'result.json')==h
        r=json.loads((folder/'result.json').read_text())
        coverage=len(set(x for row in case['rows'] for x in row[:-10]))
        assert coverage==r['coverage']
        if not r['process_launched']:
            assert mode=='aligned' and coverage<83 and r['diagnosis']=='UNKNOWN_COVERAGE' and not r['gate']
            assert not (folder/'input.json').exists()
        else:
            payload=json.loads((folder/'input.json').read_text());validate_payload(payload,case,mode)
            for p,d in r['hashes'].items():assert sha(folder/p)==d
            assert r['reaped'] and r['parent_deadline']==720
            fit=r['fit']
            if fit:
                assert fit==json.loads((folder/'stdout.txt').read_text()) and r['exitcode']==0 and not r['kill_requested']
                assert fit['input_sha256']==sha(folder/'input.json')
                assert fit['workers']==1 and fit['wall_limit']==600 and fit['deterministic_limit']==300
                assert fit['seed']==payload['seed'] and fit['ortools_version']=='9.15.6755'
                assert fit['model_counts']['selector_equalities']==(99 if mode=='aligned' else 0)
                expected,evaluation=gate(fit,case,mode)
                assert r['gate']==expected
                if evaluation is not None:assert r['evaluation']==evaluation
                stages=[json.loads(line)['stage'] for line in (folder/'events.jsonl').read_text().splitlines()]
                assert stages==['WORKER_ENTER','BUILD_ENTER','BUILD_EXIT','SOLVE_ENTER','SOLVE_EXIT','SERIALIZE']
            else:assert not r['gate'] and (r['kill_requested'] or r['exitcode']!=0)
        if mode=='aligned':aligned_gates.append((i,r['gate']))
        records.append({'mode':mode,'index':i,'diagnosis':r['diagnosis'],'coverage':coverage,
                        'status':r['fit']['status'] if r['fit'] else None,'elapsed':r.get('process_elapsed')})
    assert sorted(i for i,g in aligned_gates)==list(range(4))
    assert index['admitted']==all(g for i,g in aligned_gates)
    if not index['admitted']:assert index['ablation_workers']==0
    assert index['actual_target_fits']==0 and index['solution_claim'] is False
    # Use a real launched worker payload to test actual suffix/coordinate guards.
    existing=next((out/f'aligned_{i}'/'input.json' for i in range(4) if (out/f'aligned_{i}'/'input.json').exists()),None)
    if existing:
        i=int(existing.parent.name.split('_')[1]);valid=json.loads(existing.read_text());validate_payload(valid,cases[i],'aligned')
        bad=json.loads(json.dumps(valid));bad['rows'][0].append(cases[i]['rows'][0][-10])
        reject(lambda:validate_payload(bad,cases[i],'aligned'))
        bad=json.loads(json.dumps(valid));bad['alignments'][0][1]+=1
        reject(lambda:validate_payload(bad,cases[i],'aligned'))
    report={'status':'PASS','checker_sha256':sha(__file__),'index_sha256':sha(out/'index.json'),
            'tiny_native_oracles':32,'physical_cells':4144,'raw_relation_pairs':396,'records':records,
            'real_payload_negatives':2 if existing else 0,'admitted':index['admitted'],
            'actual_target_fits':0,'solution_claim':False,
            'limits':'Same-agent physical/source/process audit; native branches/proto construction not independently replayed. Conditional copy plants, not historical plaintext.'}
    with (out/'audit.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(json.dumps(report,sort_keys=True))


if __name__=='__main__':main()
