"""Standalone N79 physical/priority/process audit, imports no producer/model."""
import hashlib
import itertools
import json
import random
import re
import sys
from pathlib import Path
import ortools
from ortools.sat.python import cp_model,cp_model_helper

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
LENGTHS=[99,103,118,102,137,124,119,120,114]


def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(role,i):return int.from_bytes(hashlib.sha256(f'N79|20261030|{role}|{i}'.encode()).digest()[:8],'big')


def banks(deck,k,row,slots=None):
    left=list(deck[:k][::-1]);right=list(deck[k+1:]);top=deck[k]
    got=[];directions=[]
    for t,c in enumerate(row):
        if c==top:return None
        side=left if c in left else right
        radius=side.index(c)+1
        pos=k-radius if side is left else k+radius
        if slots is not None:assert pos==slots[t]
        side.remove(c);side.insert(0,top);top=c
        got.append(pos);directions.append(side is left)
    return got,directions


def priority_ranks(deck,k,row,directions):
    positions={c:j for j,c in enumerate(deck)};H=deck[k];last={};out=[]
    for t,c in enumerate(row):
        resident={}
        for x,p in positions.items():
            if x in last:
                age=last[x]
                if age==t-1:continue
                resident[x]=(directions[age+1],(1,age))
            elif x==H:
                if not t:continue
                resident[x]=(directions[0],(1,-1))
            else:resident[x]=(p<k,(0,-abs(p-k)))
        if c not in resident:return None
        side,priority=resident[c]
        assert side==directions[t]
        radius=1+sum(s==side and key>priority for x,(s,key) in resident.items())
        out.append(k-radius if side else k+radius)
        last[c]=t
    return out


def tiny_oracle(rows):
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            support=set()
            for row in rows:
                output=banks(deck,k,row)
                if output is None:break
                support.update(output[0])
            else:
                if len(support)<=2:return True
    return False


def arithmetic_preflight():
    cases=0;forbidden=0
    for deck in itertools.permutations(range(4)):
        for k in range(4):
            for row in itertools.product(range(4),repeat=4):
                if any(a==b for a,b in zip(row,row[1:])):continue
                value=banks(deck,k,row)
                if value is None:assert row[0]==deck[k];forbidden+=1
                else:assert priority_ranks(deck,k,row,value[1])==value[0]
                cases+=1
    assert (cases,forbidden)==(10368,2592)
    return cases


def regenerate(i,text):
    rng=random.Random(seed('plant',i))
    k=rng.randrange(1,82);deck=rng.sample(range(83),83)
    active=[0,82]+rng.sample([p for p in range(1,82) if p!=k],24)
    mapping=rng.sample(active,26)
    plain=[rng.randrange(26) for _ in range(1036)] if i<4 else [ord(c)-97 for c in text[160000+12000*(i-4):161036+12000*(i-4)]]
    return {'deck':deck,'depth':k,'letter_slots':mapping,'active':sorted(active)},plain


def verify_fit(fit):
    assert fit['ortools_version']=='9.15.6755'
    assert fit['workers']==1 and fit['wall_limit']==60 and fit['deterministic_limit']==30
    assert fit['wall_seconds']>=0 and fit['deterministic_time']>=0
    assert len(fit['model_proto_text_sha256'])==64 and fit['model_proto_text_bytes']>0
    # Match bound runtime files to the current exact-version runtime by content,
    # without claiming an ephemeral historical interpreter path still exists.
    known={Path(sys.executable).name:sha(sys.executable),Path(ortools.__file__).name:sha(ortools.__file__),
           Path(cp_model.__file__).name:sha(cp_model.__file__),Path(cp_model_helper.__file__).name:sha(cp_model_helper.__file__)}
    for p,h in fit['dependencies'].items():assert known[Path(p).name]==h
    assert len(fit['dependencies'])==4


def main():
    out=HERE/'results';index=json.loads((out/'index.json').read_text())
    assert index['actual_target_fits']==0 and index['solution_claim'] is False
    for p,h in index['code_hashes'].items():assert sha(HERE/p)==h
    assert sha(out/'preflight.json')==index['preflight_sha256']
    assert sha(ROOT/'data/corpus.json')==index['corpus_sha256']
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full']
    assert list(map(len,corpus.values()))==LENGTHS and sum(map(len,corpus.values()))==1036
    source=ROOT/'experiments/reserve_plaintext/resources/frankenstein.txt'
    assert sha(source)==index['source_sha256']
    text=''.join(re.findall('[a-z]',source.read_text(encoding='utf-8').lower()))
    assert digest(text)==index['normalized_source_sha256']
    preflight=json.loads((out/'preflight.json').read_text())
    arithmetic=arithmetic_preflight()
    assert len(preflight['cases'])==32
    for c in preflight['cases']:
        truth=tiny_oracle(c['rows']);assert truth==c['oracle']==bool(c['fit']['key'])
        if truth:
            key=c['fit']['key']
            for row,slots in zip(c['rows'],key['prefix_slots']):
                value=banks(key['deck'],key['depth'],row,slots)
                assert value and set(slots)<=set(key['active'])
    assert preflight['budget_tests']['zero']['status']=='UNKNOWN' and not preflight['budget_tests']['zero']['key']
    assert preflight['budget_tests']['quick']['key']
    records=[];physical=0;gates=[]
    for i,binding in enumerate(index['input_key_hashes']):
        folder=out/f'plant_{i}'
        c=json.loads((folder/'truth.json').read_text())
        r=json.loads((folder/'result.json').read_text())
        assert sha(folder/'result.json')==binding['result']
        key,plain=regenerate(i,text)
        assert key==c['key'] and digest(key)==c['key_sha256']==binding['key']
        assert [x for row in c['plain'] for x in row]==plain
        assert list(map(len,c['rows']))==LENGTHS and digest(c['rows'])==c['raw_sha256']==binding['raw']
        for raw,p,slots in zip(c['rows'],c['plain'],c['slots']):
            assert slots==[key['letter_slots'][a] for a in p]
            observed=banks(key['deck'],key['depth'],raw,slots)
            assert observed and priority_ranks(key['deck'],key['depth'],raw,observed[1])==slots
            physical+=len(raw)
        prefix=[row[:2*len(row)//3] for row in c['rows']]
        coverage=len(set(x for row in prefix for x in row))
        assert coverage==r['prefix_coverage']
        if coverage<83:
            assert not r['process_launched'] and r['diagnosis']=='UNKNOWN_COVERAGE' and r['fit'] is None
            assert not (folder/'input.json').exists()
        else:
            payload=json.loads((folder/'input.json').read_text())
            assert payload=={'rows':prefix,'n':83,'cap':26,'seed':seed('fit',i)&0x7fffffff,'wall':60,'deterministic':30}
            assert sha(folder/'input.json')==r['input_sha256']
            for name in ['stdout','stderr','events']:
                p=folder/('events.jsonl' if name=='events' else name+'.txt')
                assert sha(p)==r[name+'_sha256']
            assert r['reaped'] and r['parent_deadline']==180 and r['process_launched']
            stages=[json.loads(line)['stage'] for line in (folder/'events.jsonl').read_text().splitlines()]
            assert stages[:2]==['WORKER_ENTER','BUILD_ENTER']
            if r['kill_requested']:
                assert r['diagnosis']=='UNKNOWN_PARENT_TIMEOUT' and r['fit'] is None
            else:
                assert r['exitcode']==0 and stages==['WORKER_ENTER','BUILD_ENTER','BUILD_EXIT','SOLVE_ENTER','SOLVE_EXIT','SERIALIZE']
                fit=json.loads((folder/'stdout.txt').read_text());assert fit==r['fit']
                assert fit['seed']==payload['seed'] and fit['input_sha256']==r['input_sha256']
                verify_fit(fit)
                if fit['key']:
                    candidate=fit['key'];support=set(candidate['active']);exactslots=0;suffix=0
                    mirror=key['depth']>41
                    canonical_deck=key['deck'][::-1] if mirror else key['deck']
                    canonical_depth=82-key['depth'] if mirror else key['depth']
                    exact=candidate['deck']==canonical_deck and candidate['depth']==canonical_depth
                    for row,real_slots,returned in zip(c['rows'],c['slots'],candidate['prefix_slots']):
                        v=banks(candidate['deck'],candidate['depth'],row)
                        assert v
                        cut=2*len(row)//3
                        assert v[0][:cut]==returned and set(returned)<=support
                        true_slots=[82-p if mirror else p for p in real_slots]
                        exactslots+=sum(a==b for a,b in zip(v[0][:cut],true_slots[:cut]))
                        suffix+=sum(a in support for a in v[0][cut:])
                    assert r['gate']==bool(exact and exactslots==688 and suffix>=0.9*348)
                else:assert not r['gate']
        gates.append(r['gate'])
        records.append({'index':i,'diagnosis':r['diagnosis'],'coverage':coverage,
                        'process_elapsed':r.get('process_elapsed'),'fit_status':r['fit']['status'] if r['fit'] else None})
    assert index['admitted']==all(gates)
    if not all(gates):assert index['paired_control_fits']==0
    # Two real-artifact negatives, checked through independent physical/source logic.
    first=json.loads((out/'plant_0/truth.json').read_text())
    broken=list(first['slots'][0]);broken[0]=(broken[0]+1)%83
    try:banks(first['key']['deck'],first['key']['depth'],first['rows'][0],broken)
    except AssertionError:pass
    else:raise AssertionError('damaged slot trace accepted')
    wrong={n:list(v) for n,v in corpus.items()};wrong['W1'].pop()
    assert list(map(len,wrong.values()))!=LENGTHS
    report={'status':'PASS','checker_sha256':sha(__file__),'index_sha256':sha(out/'index.json'),
            'independent_tiny_priority_cases':arithmetic,'tiny_native_oracles':32,
            'full_physical_cells':physical,'records':records,'admitted':all(gates),'artifact_negatives':2,
            'actual_target_fits':0,'solution_claim':False,
            'limits':'Same-agent physical/metadata audit; not replay of native discarded branches, global proof or historical solution.'}
    with (out/'audit.json').open('x',encoding='utf-8') as f:json.dump(report,f,indent=2)
    print(json.dumps(report,sort_keys=True))


if __name__=='__main__':main()
