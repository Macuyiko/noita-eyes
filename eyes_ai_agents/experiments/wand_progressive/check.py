"""Independent physical-wheel/carrier and saved-profile scalar scoring audit."""
import copy,hashlib,json,math,random,sys
import numpy as np
from collections import Counter,defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT))
from experiments.homophonic_language.check import ScalarModel,verify_fit,same_scores
NAMES=('E1','W1','E2','W2','E3','W3','E4','W4','E5');MODES=('en_space','en_letters','fi_space','fi_letters')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def physical_decode(raw,q):
    result={};initial=[q.index(v) for v in range(83)]
    for name in NAMES:
        wheel=initial.copy();row=[]
        for symbol in raw[name]:row.append(wheel.index(symbol));wheel=wheel[1:]+wheel[:1]
        result[name]=row
    return result
def physical_encode(codes,q):
    result={};initial=[q.index(v) for v in range(83)]
    for name in NAMES:
        wheel=initial.copy();row=[]
        for code in codes[name]:row.append(wheel[code]);wheel=wheel[1:]+wheel[:1]
        result[name]=row
    return result
def check_fit(fit,codes,model,seed):
    records=fit.get('restarts',fit.get('completed_restarts',[]));assert [r['seed'] for r in records]==list(range(seed,seed+len(records)))
    for profile in records:
        key=profile['mapping'];assert len(key)==83 and all(0<=v<len(model.alphabet) for v in key) and profile['proposals']==250000 and 0<=profile['accepted']<=250000
        train=[''.join(model.alphabet[key[c]] for c in codes[name][:2*len(codes[name])//3]) for name in NAMES];assert math.isclose(model.score(train)['total'],profile['score'],abs_tol=1e-7)
    if fit['status']=='HEURISTIC_CANDIDATE':
        assert len(records)==8;selected=max(range(8),key=lambda i:records[i]['score']);assert fit['mapping']==records[selected]['mapping'];verify_fit(fit,codes,model)
        present={c for row in codes.values() for c in row[:2*len(row)//3]};assert fit['glyphs_absent_from_training']==sorted(set(range(83))-present)
    else:assert fit['status']=='UNKNOWN_TIMEOUT'
    return len(records)
def check_dataset(d,raw,orders,model,mi):
    index=d['index'];assert d['raw_sha256']==digest(raw) and len(d['candidates'])==2;profiles=0
    for orientation,candidate in enumerate(d['candidates']):
        codes=physical_decode(raw,orders[orientation]);assert physical_encode(codes,orders[orientation])==raw and candidate['orientation']==orientation and candidate['codes_sha256']==digest(codes)
        seed=145900+10000*mi+100*orientation if index==0 else 146500+10000*mi+100*orientation+index-1;assert candidate['seed']==seed;profiles+=check_fit(candidate['fit'],codes,model,seed)
    complete=all(c['fit']['status']=='HEURISTIC_CANDIDATE' for c in d['candidates']);winner=max(range(2),key=lambda i:d['candidates'][i]['fit']['training_score']['total']) if complete else None;assert winner==d['selected_orientation'];return profiles
def main():
    r=json.loads((P/'report.json').read_text());assert r['status']=='FINISHED_AWAITING_INDEPENDENT_AUDIT'
    for name,h in r['bindings'].items():assert sha(ROOT/name)==h,name
    source=json.loads((ROOT/'experiments/wand_name_table/report.json').read_text());words=source['members'][0]['tables'][0]['strings'];q=[sum(y.casefold()<x.casefold() for y in words) for x in words];orders=[q,[q.index(v) for v in range(83)]];assert r['orders']==orders and r['order_hashes']==[digest(q) for q in orders]
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,corpus.values()))==1036
    rawcontrols=[]
    for i,c in enumerate(r['controls']):
        rename=random.Random(145100+i).sample(range(83),83);raw={name:[rename[v] for v in corpus[name]] for name in NAMES};assert c['permutation']==rename and c['index']==i and c['raw_sha256']==digest(raw)
        for name in NAMES:assert all(a!=b for a,b in zip(raw[name],raw[name][1:])) and Counter(raw[name])==Counter(rename[v] for v in corpus[name])
        for orientation,order in enumerate(orders):
            one=physical_decode(corpus,order);two=physical_decode(raw,order);images=defaultdict(set)
            for name in NAMES:
                for a,b in zip(one[name],two[name]):images[a].add(b)
            expected={'code_sha256':digest(two),'changed_cells':sum(a!=b for name in NAMES for a,b in zip(one[name],two[name])),'global_code_relabeling_equivalent':all(len(v)==1 for v in images.values()) and len({next(iter(v)) for v in images.values()})==len(images),'inconsistent_labels':sum(len(v)>1 for v in images.values())};assert expected==c['orientations'][orientation] and expected['changed_cells']>0 and not expected['global_code_relabeling_equivalent']
        rawcontrols.append(raw)
    assert len(rawcontrols)==16
    rng=random.Random(145050);fixture={name:[rng.randrange(83) for _ in corpus[name]] for name in NAMES};assert fixture==r['preflight']['fixture'];codec_cells=0
    for order in orders+[random.Random(145060+i).sample(range(83),83) for i in range(64)]:assert physical_decode(physical_encode(fixture,order),order)==fixture;codec_cells+=1036
    assert codec_cells==r['preflight']['codec_cells']==68376
    profiles=fits=source_cells=0;gate_count=actual_count=control_count=0;summary=[];readings=[];models={}
    for mi,mode in enumerate(MODES):
        info=r['modes'][mode];model=ScalarModel(mode);models[mode]=model;assert model.alphabet==info['alphabet'] and model.normalized_sha256==info['normalized_sha256']
        sc=r['preflight']['scores'][mi];key=sc['mapping'];same_scores(sc['score'],model.score([''.join(model.alphabet[key[c]] for c in fixture[name][:2*len(fixture[name])//3]) for name in NAMES]))
        # Independent regeneration of calibration carrier and both physical codecs.
        for index,plant in enumerate(info['plants']):
            reserved=model.text[8*len(model.text)//10:];selected=reserved[(18000,19500)[index]:(18000,19500)[index]+1036]
            assert len(selected)==1036 and plant['status']=='READY';offset=0;plain={}
            for name in NAMES:plain[name]=[model.alphabet.index(c) for c in selected[offset:offset+len(corpus[name])]];offset+=len(corpus[name])
            counts=Counter(v for row in plain.values() for v in row);groups=[2 if counts[c] else 0 for c in range(len(model.alphabet))]
            while sum(groups)<83:
                c=max(counts,key=lambda c:(counts[c]/(groups[c]+1),-c));groups[c]+=1
            seed=145001+10000*mi+index;rng=random.Random(seed);labels=list(range(83));rng.shuffle(labels);mapping=[None]*83;pools={};at=0
            for c,count in enumerate(groups):
                pools[c]=labels[at:at+count]
                for label in pools[c]:mapping[label]=c
                at+=count
            codes={}
            for name in NAMES:
                code=[];previous=None
                for i,c in enumerate(plain[name]):
                    choices=[v for v in pools[c] if previous is None or (v+i)%83!=previous];value=rng.choice(choices);code.append(value);previous=(value+i)%83
                codes[name]=code
            assert plant['seed']==seed and plant['plain']==plain and plant['codes']==codes and plant['mapping']==mapping and plant['groups']==groups and plant['key_sha256']==digest(mapping) and plant['codes_sha256']==digest(codes) and plant['plaintext_sha256']==digest(plain)
            for orientation,order in enumerate(orders):
                raw=physical_encode(codes,order);assert raw==plant['raw_orientations'][orientation] and digest(raw)==plant['raw_hashes'][orientation] and physical_decode(raw,order)==codes and all(a!=b for row in raw.values() for a,b in zip(row,row[1:]));source_cells+=1036
            fitted=plant['fit'];profiles+=check_fit(fitted,codes,model,145500+10000*mi+100*index);fits+=1;gate_count+=1
            accuracy={}
            for label,suffix in [('training',False),('suffix',True)]:
                good=total=0
                for name in NAMES:
                    cut=2*len(corpus[name])//3;indices=range(cut,len(corpus[name])) if suffix else range(cut)
                    for t in indices:good+=fitted['mapping'][codes[name][t]]==plain[name][t];total+=1
                accuracy[label]=good/total
            assert accuracy==plant['accuracy'];passed=min(accuracy.values())>=.9 and fitted['training_score']['total']>fitted['constant_baselines']['training_best'] and fitted['suffix_score']['total']>fitted['constant_baselines']['suffix_best'];assert passed==plant['passed']
        admitted=info['sanity']['passed'] and len(info['plants'])==2 and all(p['passed'] for p in info['plants']);assert admitted==info['admitted']
        # Sanity is recomputed from independent normalized70-80%text.
        text=model.text[7*len(model.text)//10:8*len(model.text)//10][:1036];offset=0;segments=[]
        for name in NAMES:segments.append(text[offset:offset+len(corpus[name])]);offset+=len(corpus[name])
        same_scores(info['sanity']['reserved_text_score'],model.score(segments))
        constants=[model.score([c*len(corpus[name]) for name in NAMES])['total'] for c in model.alphabet];assert all(math.isclose(a,b,abs_tol=1e-7) for a,b in zip(constants,info['sanity']['constant_scores']))
        sanity_rng=np.random.default_rng(145200+mi);probabilities=np.array([model.p1[c] for c in model.alphabet]);random_segments=[''.join(model.alphabet[v] for v in sanity_rng.choice(len(model.alphabet),len(corpus[name]),p=probabilities)) for name in NAMES];same_scores(info['sanity']['independent_unigram_score'],model.score(random_segments))
        sanity=info['sanity']['reserved_text_score']['total']>max(max(constants),info['sanity']['independent_unigram_score']['total']);assert sanity==info['sanity']['passed']
        if not admitted:assert not info.get('datasets');continue
        assert len(info['datasets'])==17
        for index,(d,raw) in enumerate(zip(info['datasets'],[corpus]+rawcontrols)):
            assert d['index']==index;profiles+=check_dataset(d,raw,orders,model,mi);fits+=2
            if index==0:actual_count+=2
            else:control_count+=2
        actual=info['datasets'][0];winner=actual['selected_orientation'];score=actual['candidates'][winner]['fit']['suffix_score']['total'];control_scores=[d['candidates'][d['selected_orientation']]['fit']['suffix_score']['total'] for d in info['datasets'][1:]];beats=sum(score>s for s in control_scores);assert beats==info['actual_beats_controls'];summary.append({'mode':mode,'selected_orientation':winner,'actual_beats_controls':beats,'suffix_score':score,'plant_accuracies':[p['accuracy'] for p in info['plants']]})
        for candidate in actual['candidates']:
            readings.append(f"{mode} orientation {candidate['orientation']}"+'\n'+'\n'.join(name+': '+candidate['fit']['frozen_text'][name] for name in NAMES)+'\n')
    assert [gate_count,actual_count,control_count]==[r['calibration_fit_count'],r['actual_fit_count'],r['control_fit_count']]==[8,8,128] and fits==144 and profiles==1152
    damaged=0;mode='en_space';info=r['modes'][mode];d=info['datasets'][0];model=models[mode]
    for which in range(3):
        bad=copy.deepcopy(d)
        if which==0:bad['candidates'][0]['fit']['mapping'][0]=-1
        elif which==1:bad['candidates'][0]['codes_sha256']='0'*64
        else:bad['selected_orientation']=1-bad['selected_orientation']
        try:check_dataset(bad,corpus,orders,model,0)
        except (AssertionError,IndexError):damaged+=1
    assert damaged==3
    (P/'actual_readings.txt').write_text('\n'.join(readings),encoding='utf8')
    out={'status':'PASS_WAND_ORDER_PROGRESSIVE_PROFILE_AND_FROZEN_TEXT_AUDIT','summary':summary,'fits':fits,'restart_profiles':profiles,'proposals':fits*2000000,'source_codec_cells':source_cells,'preflight_codec_cells':codec_cells,'damage_cases':damaged,'report_sha256':sha(P/'report.json'),'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(__file__),'scalar_checker_sha256':sha(ROOT/'experiments/homophonic_language/check.py'),'readings_sha256':sha(P/'actual_readings.txt'),'limitations':'Conditional known-order character-map calibration; wrong-order model selection not independently recovered on plants. Rejected full annealingmoves not replayed; scores not plaintext meaning/pvalue.'}
    (P/'audit.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n');print(json.dumps(out,ensure_ascii=False))
if __name__=='__main__':main()
