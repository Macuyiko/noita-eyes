"""Independent full-profile/source/score audit. Imports no producer or GPU code."""
import copy,hashlib,json,math,random,re,time,unicodedata
from collections import Counter
from pathlib import Path
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results'
MODES=['en_space','en_letters','fi_space','fi_letters'];NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(s):return int.from_bytes(hashlib.sha256(('N123|'+s).encode()).digest()[:8],'big')
def splitflat(flat,lengths):
    offsets=np.cumsum([0]+lengths);return [list(map(int,flat[offsets[i]:offsets[i+1]])) for i in range(len(lengths))]
def independent_codes(rows,a):
    out=[]
    for row in rows:
        previous=0;codes=[]
        for value in row:codes.append((value-a*previous)%83);previous=value
        out.append(codes)
    return out
def scalar(rows,q,p):
    n=sum(map(len,rows));a=len(p);freq=Counter(x for r in rows for x in r)
    ll=sum(float(q[((r[j]*a+r[j+1])*a+r[j+2])*a+r[j+3]]) for r in rows for j in range(len(r)-3))
    prior=-sum(v*math.log(v/(n*p[c])) for c,v in freq.items())
    return dict(total=ll+prior,markov=ll,monogram_prior=prior,chars=n,per_character=(ll+prior)/n)
def assert_score(record,expected):
    assert record.keys()==expected.keys()
    for k,v in expected.items():assert abs(record[k]-v)<1e-7,(k,record[k],v)
def resource(mode):
    alphabet='abcdefghijklmnopqrstuvwxyz'+('äöå' if mode.startswith('fi') else '')+(' ' if mode.endswith('space') else '')
    text=(ROOT/f'experiments/homophonic_language/resources/{mode[:2]}.txt').read_text(encoding='utf-8-sig')
    start=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',text,re.M);end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',text,re.M)
    text=unicodedata.normalize('NFC',text[start.end():end.start()]).lower()
    if mode.endswith('space'):text=re.sub(' +',' ',''.join(c if c in alphabet[:-1] else ' ' for c in text)).strip()
    else:text=''.join(c for c in text if c in alphabet)
    lookup={c:i for i,c in enumerate(alphabet)};values=[lookup[c] for c in text];training=values[:7*len(values)//10];a=len(alphabet)
    # Counters of literal tuples, unlike the producer's numeric bincount tables.
    counters=[Counter(tuple(training[j:j+k]) for j in range(len(training)-k+1)) for k in (1,2,3,4)]
    arrays=[]
    for k,counter in enumerate(counters,1):
        counts=np.zeros((a,)*k,dtype=np.float64)
        for key,n in counter.items():counts[key]=n
        arrays.append(counts)
    p=(arrays[0]+.5)/(len(training)+.5*a);previous=p
    for counts in arrays[1:]:previous=(counts+20*previous[None,...])/(counts.sum(axis=-1)[...,None]+20)
    return alphabet,values,hashlib.sha256(text.encode()).hexdigest(),np.log(previous).ravel(),p
def xorshift(s):
    s^=(s<<13)&0xffffffff;s^=s>>17;s^=(s<<5)&0xffffffff;return s&0xffffffff
def apply(matrix,value):
    result=0
    while value:
        bit=value&-value;result^=matrix[bit.bit_length()-1];value-=bit
    return result
def jump_matrix(steps):
    acc=[1<<i for i in range(32)];base=[xorshift(v) for v in acc]
    while steps:
        if steps&1:acc=[apply(base,v) for v in acc]
        base=[apply(base,v) for v in base];steps>>=1
    return acc
def verify_profiles(profile,table,cutlengths,q,p,selected,fitseed):
    keys=profile['maps'];assert keys.shape==(664,83) and np.all(keys<len(p))
    rng=np.random.default_rng(fitseed);initial=rng.choice(len(p),size=(664,83),p=p).astype(np.uint8);seeds=rng.integers(1,2**32,size=664,dtype=np.uint32)
    assert np.array_equal(initial,profile['initial_maps']) and np.array_equal(seeds,profile['proposal_seeds'])
    matrix=jump_matrix(1000000);terminal=np.array([apply(matrix,int(s)) for s in seeds],dtype=np.uint32);assert np.array_equal(terminal,profile['terminal_rng'])
    assert np.all(profile['accepted']<=250000)
    rows=np.repeat(table,8,axis=0);text=keys[np.arange(664)[:,None],rows];starts=[];offset=0
    for n in cutlengths:starts.extend(range(offset,offset+n-3));offset+=n
    w=np.array(starts);a=len(p);indices=((text[:,w]*a+text[:,w+1])*a+text[:,w+2])*a+text[:,w+3]
    # Cast prior to arithmetic: byte keys must not overflow quad indices.
    text=text.astype(np.int64);indices=((text[:,w]*a+text[:,w+1])*a+text[:,w+2])*a+text[:,w+3]
    counts=np.array([np.bincount(r,minlength=a) for r in text]);prior=-np.sum(counts*np.log(np.maximum(counts,1)/(sum(cutlengths)*p)),axis=1)
    fresh=q[indices].sum(axis=1)+prior
    assert np.max(abs(fresh-profile['scores']))<1e-7 and np.max(abs(fresh-profile['accumulated_best']))<1e-5
    order=np.lexsort((np.tile(np.arange(8),83),np.repeat(np.arange(83),8),-fresh));winner=int(order[0]);key=keys[winner].astype(int).tolist()
    assert selected==dict(coefficient=winner//8,restart=winner%8,mapping=key,key_sha256=digest(dict(coefficient=winner//8,mapping=key)),training_total=float(profile['scores'][winner]),row=winner)
    return fresh
def main():
    started=time.monotonic();index=read(OUT/'index.json');prep=read(OUT/'preparation.json');binding=read(OUT/'bindings.json');pre=read(HERE/'preflight.json')
    assert binding['preparation_sha256']==sha(OUT/'preparation.json') and binding['run_sha256']==sha(HERE/'run.py')
    assert pre['status']=='PASS' and pre['proposals']==26624
    for f,h in pre['hashes'].items():assert sha(HERE/f)==h
    for f,h in prep['code'].items():assert sha(HERE/f)==h
    assert sha(HERE/'PROTOCOL.md')==prep['protocol_sha256'] and sha(ROOT/'data/corpus.json')==prep['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    assert sha(ROOT/'experiments/factoradic_walk/results/report.json')==prep['controls_sha256']
    for r in read(HERE/'derivation.json'):
        original=(HERE.parent/'seed_profile_gpu'/r['name']).read_bytes();assert hashlib.sha256(original).hexdigest()==r['source_sha256']
        derived=original.decode()
        if r['name'] in ['gpu.py','profile.cu','preflight.py']:derived=re.sub(r'\b(82|83)\b',lambda m:{'82':'83','83':'84'}[m[0]],derived)
        if r['name']=='preflight.py':derived=derived.replace("'PERF_PROTOCOL.md'","'PROTOCOL.md'")
        assert (HERE/r['name']).read_bytes()==derived.encode() and sha(HERE/r['name'])==r['derived_sha256']
    # Independent jump implementation also tested against literal repeated RNG.
    for steps in [0,1,2,4,127,1000]:
        matrix=jump_matrix(steps)
        for original in [1,17,0xffffffff,1234567]:
            state=original
            for _ in range(steps):state=xorshift(state)
            assert apply(matrix,original)==state
    raw=[read(ROOT/'data/corpus.json')['full'][n] for n in NAMES];lengths=list(map(len,raw));cuts=[2*n//3 for n in lengths];assert lengths==prep['lengths'] and cuts==prep['cuts'] and sum(cuts)==688
    controls=read(ROOT/'experiments/factoradic_walk/results/report.json')['controls'];checked_controls=0
    for control in controls:
        forward={};inverse={}
        for r,s in zip(raw,control['rows']):
            assert len(r)==len(s) and r[0]==s[0]
            for x,y in zip(r,s):assert forward.setdefault(x,y)==y and inverse.setdefault(y,x)==x
        assert len(forward)==len(inverse)==83 and forward[66]==66 and forward[5]==5;checked_controls+=1
    models={};records={};profiles=0;codec_cells=0;negative_count=0;full_texts={}
    for mode in MODES:
        alphabet,values,nh,q,p=resource(mode);mi=prep['modes'][mode];meta=read(mi['model_json']);npz=np.load(mi['model_npz'],allow_pickle=False)
        assert sha(mi['model_npz'])==mi['npz_sha256']==meta['npz_sha256'] and sha(mi['model_json'])==mi['model_json_sha256'];assert alphabet==meta['alphabet'] and nh==meta['normalized_sha256']
        assert np.max(abs(q-npz['quad_scores']))<1e-12 and np.max(abs(p-npz['unigrams']))<1e-12
        assert hashlib.sha256(q.astype('<f8').tobytes()+p.astype('<f8').tobytes()).hexdigest()==meta['model_sha256']
        tail=values[8*len(values)//10:];models[mode]=(q,p);full_texts[mode]={}
        for name in [n.split('/')[1] for n in index['performed'] if n.startswith(mode+'/')]:
            folder=OUT/mode/name;path=folder/'result.json';r=read(path);source=read(folder/'source.json');data=read(folder/'input.json');fit=r['fit'];assert sha(path)==index['result_hashes'][mode+'/'+name]
            assert r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['elapsed_seconds']<720 and r['parent_deadline']==720
            for f,h in r['hashes'].items():assert sha(folder/f)==h
            assert fit['status']=='HEURISTIC_CANDIDATE' and fit['steps_completed']==250000 and fit['proposals']==166000000 and fit['seconds']<600 and not fit['global_optimum']
            for f,h in fit['code'].items():assert sha(HERE/f)==h
            assert fit['input_sha256']==sha(folder/'input.json') and fit['model_npz_sha256']==sha(mi['model_npz'])
            assert set(data)=={'raw_prefixes','mode','seed','model_npz','model_json','npz_sha256','model_json_sha256'} and data['mode']==mode and data['seed']==seed(f'{mode}|fit|{name}')
            assert data['raw_prefixes']==[row[:c] for row,c in zip(source['raw_rows'],cuts)]
            if name=='actual':assert source['raw_rows']==raw
            elif name.startswith('control'):assert source['raw_rows']==controls[int(name[7:])]['rows']
            else:
                i=int(name[-1]);offset=(len(tail)-1036)*(i+1)//3;truth=splitflat(tail[offset:offset+1036],lengths)
                assert source['plain']==truth and source['source_offset']==offset and source['source_sha256']==digest(truth)
                assert source['coefficient']==2+seed(f'{mode}|coefficient|{i}')%80
                z=independent_codes(source['raw_rows'],source['coefficient']);assert z==source['codes'] and [[source['mapping'][v] for v in rr] for rr in z]==truth
                assert source['key_sha256']==digest(dict(coefficient=source['coefficient'],mapping=source['mapping'])) and source['retries']==0
                assert all(x!=y for rr in source['raw_rows'] for x,y in zip(rr,rr[1:]))
            table=np.array([sum(independent_codes(data['raw_prefixes'],a),[]) for a in range(83)],dtype=np.uint8);assert np.array_equal(table,np.load(folder/'code_table.npy',allow_pickle=False));codec_cells+=table.size
            with np.load(folder/'profiles.npz',allow_pickle=False) as loaded:profile={k:loaded[k] for k in loaded.files}
            selected=fit['selected'];verify_profiles(profile,table,cuts,q,p,selected,data['seed']);profiles+=664
            decoded=[[selected['mapping'][z] for z in row] for row in independent_codes(source['raw_rows'],selected['coefficient'])];prefix=[row[:c] for row,c in zip(decoded,cuts)];suffix=[row[c:] for row,c in zip(decoded,cuts)];e=r['evaluation']
            assert_score(e['training_score'],scalar(prefix,q,p));assert_score(e['suffix_score'],scalar(suffix,q,p));assert abs(e['training_score']['total']-selected['training_total'])<1e-6
            baselines=[max(scalar([[v]*n for n in shape],q,p)['total'] for v in range(len(p))) for shape in [cuts,[n-c for n,c in zip(lengths,cuts)]]];assert np.max(abs(np.array(e['constant_baselines'])-baselines))<1e-7
            text=dict(zip(NAMES,[''.join(alphabet[v] for v in row) for row in decoded]));assert e['frozen_text']==text and e['meaning_claim'] is False
            if name.startswith('plant'):
                truth=source['plain'];good=[sum(a==b for row,t,c in zip(decoded,truth,cuts) for a,b in zip(row[:c] if part==0 else row[c:],t[:c] if part==0 else t[c:])) for part in (0,1)]
                assert e['correct']==good and e['totals']==[688,348] and e['recovery_gate']==(good[0]>=.9*688 and good[1]>=.9*348 and e['suffix_score']['total']>baselines[1])
                assert e['coefficient_recovered']==(selected['coefficient']==source['coefficient'])
            elif name=='actual':full_texts[mode]=text
            records[mode+'/'+name]=r
            # Run three damaged artifacts through the same profile verification.
            if not negative_count:
                for kind in ['score','selection','terminal_rng']:
                    bad={k:v.copy() for k,v in profile.items()};s=copy.deepcopy(selected)
                    if kind=='score':bad['scores'][0]+=1
                    elif kind=='selection':s['coefficient']=(s['coefficient']+1)%83
                    else:bad['terminal_rng'][0]^=np.uint32(1)
                    try:verify_profiles(bad,table,cuts,q,p,s,data['seed'])
                    except AssertionError:negative_count+=1
                    else:raise AssertionError('Damaged artifact accepted:'+kind)
            print('AUDIT',mode,name,'PASS',flush=True)
    assert index['first_stage_passed']==all(records['en_space/plant'+str(i)]['evaluation']['recovery_gate'] for i in (0,1))
    margins={}
    for mode in MODES:
        plants=[records.get(mode+'/plant'+str(i)) for i in (0,1)];admitted=index['first_stage_passed'] and all(r and r['evaluation']['recovery_gate'] for r in plants);info=index['modes'][mode];assert info['admitted']==admitted
        if admitted:
            a=records[mode+'/actual']['evaluation']['suffix_score']['total'];cs=[records[mode+'/control'+str(i)]['evaluation']['suffix_score']['total'] for i in range(16)]
            assert abs(info['actual_suffix_per_char']-a/348)<1e-9 and info['controls_at_least_actual']==sum(v>=a for v in cs)
            assert np.max(abs(np.array(info['control_suffix_range_per_char'])-np.array([min(cs),max(cs)])/348))<1e-9
            for name in ['actual']+[f'control{i}' for i in range(16)]:
                e=records[mode+'/'+name]['evaluation'];margins.setdefault(name,[]).append((e['suffix_score']['total']-e['constant_baselines'][1])/348)
    assert index['max_suffix_margin_over_admitted_modes']=={n:max(v) for n,v in margins.items()} and index['solution_claim'] is False
    assert set(index['performed'])==set(records) and negative_count==3
    result=dict(status='PASS_COMPLETE_LINEAR_FEEDBACK_AUDIT',fits=len(records),profiles=profiles,codec_cells=codec_cells,raw_corpus_cells=1036,global_controls=checked_controls,random_proposal_trace_steps=26624,damaged_artifacts_rejected=negative_count,all_planted_coefficients_recovered=all(r['evaluation']['coefficient_recovered'] for n,r in records.items() if '/plant' in n),index_sha256=sha(OUT/'index.json'),code_sha256=sha(__file__),seconds=time.monotonic()-started,scope='All saved profiles and inputs/evaluation; no replay of every full rejected proposal or global optimum proof; no plaintext meaning assertion.')
    with (OUT/'audit.json').open('x') as f:json.dump(result,f,indent=2)
    with (OUT/'actual_texts.json').open('x',encoding='utf-8') as f:json.dump(full_texts,f,indent=2,ensure_ascii=False)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
