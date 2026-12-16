"""Independent conditioning, padding, physical, scalar and artifact audit."""
import copy
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import random

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
spec=importlib.util.spec_from_file_location('n95_independent_physical',ROOT/'experiments/joint_token_order/check.py');B=importlib.util.module_from_spec(spec);spec.loader.exec_module(B)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(kind,i,short=False):return int.from_bytes(hashlib.sha256(f'N95|20261103|{kind}|{i}'.encode()).digest()[:4 if short else 8],'big') & (0x7fffffff if short else (1<<64)-1)

def reproduce(j,lengths):
    rng=random.Random(seed('candidate',j));d=list(range(83));rng.shuffle(d);k=rng.randrange(83);required={0,82}-{k}
    S=sorted(required|set(rng.sample(sorted(set(range(83))-{k}-required),26-len(required))));rows=[];slots=[]
    for length in lengths:
        pos=tuple(d.index(b) for b in range(83));row=[];q=[]
        for _ in range(length):
            p=rng.choice(S);card=pos.index(p);row.append(card);q.append(p)
            pos=tuple(k if b==card else v-1 if p<v<=k else v+1 if k<=v<p else v for b,v in enumerate(pos))
        rows.append(row);slots.append(q)
    return dict(key=dict(deck=d,depth=k,active=S),rows=rows,slots=slots)

def payload(data,source,i):
    assert set(data)=={'rows','n','cap','H','label_order','seed','wall'}
    assert (data['n'],data['cap'],data['wall'],data['seed'])==(83,26,180,seed('search',i,True))
    assert data['rows']==[row[:-10] for row in source['rows']] and sum(map(len,data['rows']))==946
    assert len({v for row in data['rows'] for v in row})==83 and sorted(data['label_order'])==list(range(83))
    assert data['H']==source['key']['deck'][source['key']['depth']] and data['seed']!=source['candidate_seed']

def main():
    index=read(OUT/'index.json');binding=read(OUT/'bindings.json');pre=read(OUT/'preflight.json');elig=read(OUT/'eligibility.json')
    assert sha(OUT/'bindings.json')==index['bindings_sha256'] and sha(OUT/'preflight.json')==binding['preflight_sha256'] and sha(OUT/'eligibility.json')==binding['eligibility_sha256']==pre['eligibility_sha256']
    for f,h in binding['code'].items():assert sha(HERE/f)==h
    for f,h in pre['hashes'].items():assert sha(HERE/f)==h
    assert sha(ROOT/'experiments/joint_token_order/run.py')==binding['evaluator_sha256']
    assert sha(ROOT/'experiments/affine_token_slots/results/bindings.json')==binding['prior_affine_binding_sha256']
    assert sha(ROOT/'experiments/bank_tokens/tokens.py')==binding['token_kernel_sha256']
    assert sha(ROOT/'experiments/bank_completion/results/budget.json')==binding['watchdog_sha256']
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==elig['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    full=read(corpus)['full'];lengths=[len(full[n]) for n in ['E1','W1','E2','W2','E3','W3','E4','W4','E5']];assert sum(lengths)==1036 and lengths==elig['lengths']
    assert len(elig['candidates'])==64;fresh={};eligible=[]
    for j,c in enumerate(elig['candidates']):
        assert c['candidate']==j and c['seed']==seed('candidate',j)
        source=reproduce(j,lengths);coverage=len({v for row in source['rows'] for v in row[:-10]})
        assert c['coverage']==coverage and c['key_sha256']==digest(source['key']) and c['rows_sha256']==digest(source['rows']) and c['slots_sha256']==digest(source['slots'])
        if coverage==83:eligible.append(j)
        if j in elig['selected']:fresh[j]=source
    assert elig['selected']==eligible[:4] and len(fresh)==4
    assert len(pre['padding'])==1334;seen=set()
    for p in pre['padding']:
        n,k,cap=p['n'],p['k'],p['cap'];used=set(p['used']);assert k not in used and used and used<=set(range(n)) and 1<=cap<n
        plain=math.comb(n-1-len(used),cap-len(used)) if cap>=len(used) else 0;required=used|({0,n-1}-{k})
        fullpad=math.comb(n-1-len(required),cap-len(required)) if cap>=len(required) else 0
        assert p['pad_count']==plain and p['full_pad_count']==fullpad;seen.add((n,k,tuple(sorted(used)),cap))
    expected={(n,k,S,cap) for n in range(2,7) for k in range(n) for size in range(1,n) for S in itertools.combinations(sorted(set(range(n))-{k}),size) for cap in range(1,n)}
    assert seen==expected
    oldpath=ROOT/'experiments/joint_token_order/results/preflight.json';assert sha(oldpath)==pre['prior_tiny_sha256'];old=read(oldpath)
    for case,r in zip(old['tiny'],pre['tiny']):
        expected=False
        for d in itertools.permutations(range(4)):
            k=d.index(case['H']);q=B.physical(d,k,case['rows']);used={v for row in q for v in row};needed=used|({0,3}-{k})
            if k not in used and len(needed)<=case['cap']:expected=True
        assert r['expected']==expected and r['status']==('OPTIMAL' if expected else 'INFEASIBLE')
    # Verify the exact two model substitutions without importing either model.
    oldmodel=(ROOT/'experiments/affine_token_slots/model.py').read_text();newmodel=(HERE/'model.py').read_text()
    a="""    active=[m.NewBoolVar(f'active_{j}') for j in range(n)];m.Add(sum(active)<=cap);m.AddElement(k,active,0)
    zero=m.NewBoolVar('insertion_zero');m.Add(k==0).OnlyEnforceIf(zero);m.Add(k!=0).OnlyEnforceIf(zero.Not())
    m.Add(active[n-1]==1);m.Add(active[0]+zero==1)"""
    b="""    assert 1<=cap<=n-1
    active=[m.NewIntVar(0,n-1,f'alphabet_{j}') for j in range(cap)]
    for j,v in enumerate(active):
        m.Add(v!=k)
        if j:m.Add(active[j-1]<v)
    zero=m.NewBoolVar('insertion_zero');m.Add(k==0).OnlyEnforceIf(zero);m.Add(k!=0).OnlyEnforceIf(zero.Not())
    m.Add(active[-1]==n-1);m.Add(active[0]==0).OnlyEnforceIf(zero.Not())"""
    assert oldmodel.count(a)==1;oldmodel=oldmodel.replace(a,b)
    a='                m.AddElement(slot,active,1);cache[key]=slot';b="                letter=m.NewIntVar(0,cap-1,f'letter_{len(cache)}');m.AddElement(letter,active,slot);cache[key]=slot"
    assert oldmodel.count(a)==1 and oldmodel.replace(a,b)==newmodel
    oldworker=(ROOT/'experiments/joint_token_order/worker.py').read_text();assert oldworker.replace('active=[j for j,v in enumerate(active) if solver.Value(v)]','active=[solver.Value(v) for v in active]')==(HERE/'worker.py').read_text()
    sources={};inputs={};source_cells=0;records=[];models={};key_hashes={}
    names=[f'plant{i}_{kind}' for i in range(4) for kind in ['original','renamed']]
    for i,j in enumerate(elig['selected']):
        src=fresh[j];perm=list(range(83));random.Random(seed('rename',i)).shuffle(perm)
        for renamed in [False,True]:
            transform=perm if renamed else list(range(83));name=f'plant{i}_'+('renamed' if renamed else 'original');folder=OUT/name;s=read(folder/'source.json');data=read(folder/'input.json');payload(data,s,i)
            assert sha(folder/'source.json')==binding['sources'][name] and sha(folder/'input.json')==binding['inputs'][name]
            assert s['rows']==[[transform[b] for b in row] for row in src['rows']] and s['slots']==src['slots']
            assert s['key']==dict(deck=[transform[b] for b in src['key']['deck']],depth=src['key']['depth'],active=src['key']['active']) and s['key_sha256']==digest(s['key'])
            assert data['label_order']==transform and s['candidate_index']==j and s['candidate_seed']==seed('candidate',j)
            assert B.physical(s['key']['deck'],s['key']['depth'],s['rows'])==s['slots']==B.formula(s['key']['deck'],s['key']['depth'],s['rows']);source_cells+=1036
            sources[name]=s;inputs[name]=data;key_hashes[name]=dict(truth=s['key_sha256'],candidate=None)
        fixed=pre['fixed_truth'][i];assert fixed['status']=='OPTIMAL' and fixed['source_sha256']==sha(OUT/f'plant{i}_original/source.json')
    for name,h in index['result_hashes'].items():
        folder=OUT/name;assert sha(folder/'result.json')==h;r=read(folder/'result.json');fit=r['fit'];data=inputs[name];s=sources[name]
        assert all(sha(folder/f)==v for f,v in r['hashes'].items()) and fit==json.loads((folder/'stdout.txt').read_text()) and fit['input_sha256']==sha(folder/'input.json')
        assert r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['parent_deadline']==240
        assert fit['ortools_version']=='9.15.6755' and (fit['workers'],fit['wall_limit'],fit['deterministic_limit'],fit['seed'])==(1,180,None,data['seed'])
        assert all(sha(HERE/f)==v for f,v in fit['code_sha256'].items()) and all(sha(p)==v for p,v in fit['runtime_files'].items())
        assert [json.loads(x)['stage'] for x in (folder/'events.jsonl').read_text().splitlines()]==['WORKER_ENTER','BUILD_ENTER','BUILD_EXIT','SOLVE_ENTER','SOLVE_EXIT']
        if fit['key']:
            key=fit['key'];assert key['active']==sorted(set(key['active'])) and len(key['active'])==26;B.validate_key(key,data)
            q=B.physical(key['deck'],key['depth'],s['rows']);correct=[[0,0],[0,0]];member=0
            for row,want,part in zip(q,s['slots'],data['rows']):
                cut=len(part);member+=sum(p in key['active'] for p in row[cut:])
                for g in [0,1]:
                    target=[82-p if g else p for p in want];correct[g][0]+=sum(a==b for a,b in zip(row[:cut],target[:cut]));correct[g][1]+=sum(a==b for a,b in zip(row[cut:],target[cut:]))
            want=set(s['key']['deck'][:s['key']['depth']]);left=set(key['deck'][:key['depth']]);banks=[left==want,left==set(range(83))-{data['H']}-want]
            gate=any(banks[g] and correct[g][0]>=.95*946 and correct[g][1]>=81 for g in [0,1]) and member>=81;e=r['evaluation']
            assert e['gate']==gate and e['correct_slots_by_gauge']==correct and e['banks_match_by_gauge']==banks and e['frozen_suffix_membership']==member
            key_hashes[name]['candidate']=digest(key)
        else:assert fit['status']=='UNKNOWN' and not r['evaluation']['gate']
        models[name]=fit['model_proto_text_sha256'];records.append(dict(case=name,status=fit['status'],gate=r['evaluation']['gate'],wall_seconds=fit['wall_seconds'],deterministic_time=fit['deterministic_time'],
            branches=fit['branches'],conflicts=fit['conflicts'],process_seconds=r['elapsed'],model_stats=fit['model_stats'],response_stats=fit['response_stats']))
    assert len(records)==index['performed_fits'] and index['planned_fits']==8 and index['actual_fits']==0 and not index['actual_admission'] and not index['solution_claim']
    assert set(index['result_hashes'])==set(names[:len(records)]) and index['unrun']==names[len(records):]
    for i in range(0,len(records),2):assert models[names[i]]==models[names[i+1]]
    assert index['conjugate_models_identical']
    first=all(r['gate'] for r in records[:2]);assert index['first_pair_gate']==first and len(records)==(8 if first else 2)
    assert index['all4_fixedH_capability_gate']==(len(records)==8 and all(r['gate'] for r in records))
    s=sources[names[0]];data=inputs[names[0]]
    for kind in ['suffix','key']:
        bad=copy.deepcopy(data)
        if kind=='suffix':bad['rows'][0].append(s['rows'][0][len(bad['rows'][0])])
        else:bad['initial_deck']=s['key']['deck']
        try:payload(bad,s,0)
        except AssertionError:pass
        else:raise AssertionError('damaged input accepted')
    key=copy.deepcopy(s['key']);key['prefix_slots']=B.physical(key['deck'],key['depth'],data['rows']);B.validate_key(key,data);key['prefix_slots'][0][0]=-1
    try:B.validate_key(key,data)
    except AssertionError:pass
    else:raise AssertionError('damaged witness accepted')
    result=dict(status='PASS',checker_sha256=sha(__file__),independent_physical_checker_sha256=sha(ROOT/'experiments/joint_token_order/check.py'),index_sha256=sha(OUT/'index.json'),
        candidates_checked=64,selected=elig['selected'],padding_oracles=1334,tiny_oracles=64,source_key_cells=source_cells,performed=len(records),unrun=index['unrun'],records=records,key_hashes=key_hashes,
        gate=index['all4_fixedH_capability_gate'],damaged_artifacts_rejected=3,limitation='Same-agent independent conditioning/padding/source/physical/scalar/artifact audit; not native encoding/search proof, causal speed test, unknown-H or Noita meaning admission.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(result,f,indent=2)
    print(json.dumps({k:v for k,v in result.items() if k not in ['key_hashes','records']}));print('records',[(r['case'],r['status'],r['gate'],r['wall_seconds']) for r in records])
if __name__=='__main__':main()
