import bisect,collections,hashlib,importlib.util,itertools,json,math,random
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parents[1]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
canonical=lambda o:json.dumps(o,sort_keys=True,separators=(',',':')).encode()
digest=lambda o:hashlib.sha256(canonical(o)).hexdigest()
helper=R/'experiments/multiplicative_reset/check.py';previous=json.loads((helper.parent/'check.json').read_bytes());assert sha(helper)==previous['checker_sha256']
spec=importlib.util.spec_from_file_location('independent_counter_model',helper);audit=importlib.util.module_from_spec(spec);spec.loader.exec_module(audit)

def expanded(rows):return [[2*v+j for v in row for j in (0,1)] for row in rows]

def valid(key):return len(key)==166 and all(0<=v<37 for v in key) and len({tuple(key[2*i:2*i+2]) for i in range(83)})==83

def plantcheck(plant,shape,names,weights,score,index):
    seed=367001+index;assert plant['seed']==seed;rng=random.Random(seed);cumulative=list(itertools.accumulate(weights));pool=[]
    while len(pool)<83:
        pair=bisect.bisect(cumulative,rng.random()*cumulative[-1],0,len(cumulative)-1)
        if pair not in pool:pool.append(pair)
    key=[c for pair in pool for c in divmod(pair,37)];assert valid(key) and plant['pairs']==pool and plant['key']==key and plant['key_sha256']==digest(key)
    bodies={};plaintext={};cache={}
    def weight(context,a,b):
        word=tuple(context)+(a,b)
        if word not in cache:cache[word]=score([list(word)])['markov']
        return cache[word]
    for name in names:
        raw=[];text=[];context=[36,36,36];last=-1
        for _ in range(len(shape[name])-1):
            logs=[-math.inf if i==last else weight(context,*divmod(pair,37)) for i,pair in enumerate(pool)];peak=max(logs);cum=list(itertools.accumulate(math.exp(v-peak) for v in logs));label=bisect.bisect(cum,rng.random()*cum[-1],0,len(cum)-1);a,b=divmod(pool[label],37);raw.append(label);text.extend([a,b]);context=[context[-1],a,b];last=label
        bodies[name]=raw;plaintext[name]=text
    raw={n:[rng.randrange(83)]+bodies[n] for n in names};assert raw==plant['raw'] and plaintext==plant['plaintext'] and digest(raw)==plant['input_sha256']
    assert plant['full_coverage']==len({v for row in bodies.values() for v in row}) and plant['prefix_coverage']==len({v for row in raw.values() for v in row[1:2*len(row)//3]})
    assert all([key[2*v+j] for v in row for j in (0,1)]==plaintext[n] for n,row in bodies.items())
    return sum(map(len,raw.values()))

def fitcheck(entry,raw,names,seed,alphabet,score):
    assert entry['input_sha256']==digest(raw);f=entry['result'];assert f['status']=='HEURISTIC_CANDIDATE';freeze=f['freeze'];file=P/(entry['label']+'.freeze.json');assert freeze==json.loads(file.read_bytes()) and freeze['input_sha256']==digest(raw)
    prefix=expanded([raw[n][1:2*len(raw[n])//3] for n in names]);suffix=expanded([raw[n][2*len(raw[n])//3:] for n in names]);assert sum(map(len,prefix))==1358 and sum(map(len,suffix))==696
    assert len(freeze['runs'])==8;maps=0;proposals=0;accepted=0
    for index,run in enumerate(freeze['runs']):
        assert run['seed']==seed+index and run['evaluated']==16*83*1287 and run['global_proposals']==16*666 and 0<=run['global_accepted']<=run['global_proposals'] and 0<=run['changed']<=16*83
        assert len(run['stage_keys'])==len(run['stage_scores'])==32
        for key,value in [(run['key'],run['score']),(run['final_key'],run['final_score'])]+list(zip(run['stage_keys'],run['stage_scores'])):
            assert valid(key);independent=score([[key[v] for v in row] for row in prefix])['total'];assert abs(value-independent)<1e-6 and run['score']>=value-1e-6;maps+=1
        assert run['stage_keys'][-1]==run['final_key'] and abs(run['stage_scores'][-1]-run['final_score'])<1e-6
        proposals+=run['global_proposals'];accepted+=run['global_accepted']
    key=freeze['key'];assert key in [x['key'] for x in freeze['runs']] and digest(key)==freeze['key_sha256'];measured=score([[key[v] for v in row] for row in prefix])['total'];assert abs(measured-freeze['score'])<1e-6 and measured>=max(x['score'] for x in freeze['runs'])-1e-6
    decoded={n:[key[2*v+j] for v in raw[n][1:] for j in (0,1)] for n in names};assert decoded==f['decoded'] and f['texts']=={n:''.join(alphabet[c] for c in row) for n,row in decoded.items()}
    for field,parts in [('train_score',prefix),('reserve_score',suffix)]:
        independent=score([[key[v] for v in row] for row in parts]);assert set(independent)==set(f[field])
        for k,v in independent.items():assert abs(v-f[field][k])<1e-6
    return dict(retained_maps=maps,global_proposals=proposals,global_accepted=accepted,pair_scores=8*16*83*1287)

def main():
    result=json.loads((P/'result.json').read_bytes());assert result['terminal']
    for name,digest_value in result['hashes'].items():assert sha(R/name)==digest_value
    alphabet,values,score=audit.language('en',result['model']);train=values[:7*len(values)//10];counts=collections.Counter(zip(train,train[1:]));weights=np.array([counts[a,b]+.5 for a in range(37) for b in range(37)],np.float64);weights/=weights.sum();assert weights.tolist()==result['pair_weights']
    vector_checks=0
    for f in result['preflight']:
        key=f['key'];assert valid(key);rows=expanded(f['raw']);before=score([[key[v] for v in row] for row in rows])['total'];assert len(f['deltas'])==666
        for (a,b),delta in zip(itertools.combinations(range(37),2),f['deltas']):
            trial=[b if c==a else a if c==b else c for c in key];assert valid(trial);measured=score([[trial[v] for v in row] for row in rows])['total'];assert abs(measured-before-delta)<1e-6;vector_checks+=1
    assert len(result['preflight'])==2 and vector_checks==1332
    corpus=json.loads((R/'data/corpus.json').read_bytes());names=corpus['names'];shape={n:corpus['full'][n] for n in names};assert sum(map(len,shape.values()))==1036 and len(result['plants'])==2
    cells=sum(plantcheck(plant,shape,names,weights,score,index) for index,plant in enumerate(result['plants']))
    ci=json.loads((R/'experiments/omission_actual/inputs.json').read_bytes());control=dict(zip(names,next(c['full'] for c in ci['cases'] if c['name']=='control')))
    c3=lambda raw:collections.Counter(tuple(row[i:i+3]) for row in raw.values() for i in range(1,2*len(row)//3-2));assert c3(shape)!=c3(control)
    assert len(result['profiles']) in (2,4);gate=True;facts=[];diagnosis=[]
    for i,plant in enumerate(result['plants']):
        entry=result['profiles'][i];assert entry['label']==f'plant{i}';raw={n:plant['raw'][n] for n in names};facts.append(fitcheck(entry,raw,names,367100+10*i,alphabet,score));f=entry['result'];truth=plant['plaintext'];decoded=f['decoded']
        correct=sum(a==b for n,row in raw.items() for a,b in zip(decoded[n][2*(2*len(row)//3-1):],truth[n][2*(2*len(row)//3-1):]));blocks=sum(decoded[n][2*j:2*j+2]==truth[n][2*j:2*j+2] for n,row in raw.items() for j in range(2*len(row)//3-1,len(row)-1));assert correct==entry['reserve_characters_correct'] and blocks==entry['reserve_blocks_correct'] and entry['passed']==(correct>=627);gate&=entry['passed']
        confusion=collections.Counter((a,b) for n,row in raw.items() for a,b in zip(decoded[n][2*(2*len(row)//3-1):],truth[n][2*(2*len(row)//3-1):]))
        upper=sum(max((confusion[a,b] for b in range(37)),default=0) for a in range(37));assert correct<=upper<=696
        # Post-selection diagnostic only: row maxima even allow non-bijective relabeling.
        # Therefore this is a rigorous upper bound for every global permutation too.
        key=plant['key'];prefix=expanded([row[1:2*len(row)//3] for row in raw.values()]);diagnosis.append(dict(label=entry['label'],reserved_characters_correct=correct,reserved_total=696,reserved_blocks_correct=blocks,passed=entry['passed'],true_training_score_post_selection_no_refit=score([[key[v] for v in row] for row in prefix])['total'],selected_training_score=f['freeze']['score'],post_selection_any_global_relabel_reserved_accuracy_upper_bound=upper,reserved_confusion_matrix=[[confusion[a,b] for b in range(37)] for a in range(37)]))
    assert result['gate']==gate and len(result['profiles'])==(4 if gate else 2)
    if gate:
        for entry,label,raw,seed in [(result['profiles'][2],'actual',shape,367500),(result['profiles'][3],'control',control,367600)]:assert entry['label']==label;facts.append(fitcheck(entry,raw,names,seed,alphabet,score))
    receipt=dict(status='PASS',global_delta_scores_checked=vector_checks,physical_fixture_raw_cells=cells,fits=len(facts),checked_retained_maps=sum(x['retained_maps'] for x in facts),global_proposals=sum(x['global_proposals'] for x in facts),global_accepted=sum(x['global_accepted'] for x in facts),legal_pair_scores=sum(x['pair_scores'] for x in facts),gate=gate,diagnostics=diagnosis,result_sha256=sha(P/'result.json'),checker_sha256=sha(Path(__file__)),independent_counter_helper_sha256=sha(helper))
    (P/'check.json').write_bytes(json.dumps(receipt,indent=2).encode()+b'\n')
    summary=dict(receipt);summary['diagnostics']=[{k:v for k,v in item.items() if k!='reserved_confusion_matrix'} for item in diagnosis];print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
