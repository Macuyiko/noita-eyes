import hashlib,json,math,random,sys,time
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
import numba
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'experiments/homophonic_language'))
from experiments.homophonic_language import run as old
NAMES=old.NAMES;MODES=old.MODES;OFFSETS=(18000,19500)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
def decode(raw,q):return {name:[(q[c]-i)%83 for i,c in enumerate(raw[name])] for name in NAMES}
def encode(codes,q):
    inverse=[q.index(v) for v in range(83)];return {name:[inverse[(v+i)%83] for i,v in enumerate(codes[name])] for name in NAMES}
def info(raw,changed,q):
    one=decode(raw,q);two=decode(changed,q);images=defaultdict(set)
    for name in NAMES:
        for a,b in zip(one[name],two[name]):images[a].add(b)
    equivalent=all(len(v)==1 for v in images.values()) and len({next(iter(v)) for v in images.values()})==len(images)
    return {'code_sha256':digest(two),'changed_cells':sum(a!=b for name in NAMES for a,b in zip(one[name],two[name])),'global_code_relabeling_equivalent':equivalent,'inconsistent_labels':sum(len(v)>1 for v in images.values())}
def plant(model,lengths,mode_index,index,orders):
    reserved=model['values'][8*len(model['values'])//10:];selected=reserved[OFFSETS[index]:OFFSETS[index]+1036]
    if len(selected)!=1036:return {'status':'UNKNOWN_PASSAGE','offset':OFFSETS[index]}
    plain=old.chunks(selected,lengths);counts=Counter(v for row in plain.values() for v in row);groups=[2 if counts[i] else 0 for i in range(model['size'])]
    assert sum(groups)<=83
    while sum(groups)<83:
        c=max(counts,key=lambda c:(counts[c]/(groups[c]+1),-c));groups[c]+=1
    rng=random.Random(145001+10000*mode_index+index);labels=list(range(83));rng.shuffle(labels);pools={};mapping=[None]*83;at=0
    for c,number in enumerate(groups):
        pools[c]=labels[at:at+number]
        for label in pools[c]:mapping[label]=c
        at+=number
    codes={}
    for name in NAMES:
        row=[];previous=None
        for i,c in enumerate(plain[name]):
            options=[v for v in pools[c] if previous is None or (v+i)%83!=previous];assert options;code=rng.choice(options);row.append(code);previous=(code+i)%83
        codes[name]=row
    raws=[encode(codes,q) for q in orders]
    for q,raw in zip(orders,raws):assert decode(raw,q)==codes and all(a!=b for row in raw.values() for a,b in zip(row,row[1:]))
    return {'status':'READY','offset':OFFSETS[index],'seed':145001+10000*mode_index+index,'plain':plain,'codes':codes,'mapping':mapping,'raw_orientations':raws,'groups':groups,'key_sha256':digest(mapping),'codes_sha256':digest(codes),'plaintext_sha256':digest(plain),'raw_hashes':[digest(r) for r in raws]}
def fit(codes,model,seed):
    training,_=old.split(codes);grams,counts,affected,sizes=old.layout(training);mono=old.monogram_table(688,model['unigrams']);profiles=[];best=-math.inf;selected=None;start=time.monotonic()
    for restart in range(8):
        if time.monotonic()-start>=600:return {'status':'UNKNOWN_TIMEOUT','completed_restarts':profiles}
        value,key,accepted=old.anneal(grams,counts,affected,sizes,model['quad_scores'],mono,model['unigrams'],250000,seed+restart)
        score=old.score_segments([key[row] for row in training],model);assert math.isclose(value,score['total'],abs_tol=1e-6)
        profiles.append({'seed':seed+restart,'mapping':key.tolist(),'score':score['total'],'accepted':int(accepted),'proposals':250000})
        if score['total']>best:best=score['total'];selected=key.tolist()
    result={'status':'HEURISTIC_CANDIDATE','mapping':selected,'key_sha256':digest(selected),'restart_selection':'highest training objective only','restarts':profiles,'training_score':old.score_segments([np.array(selected)[row] for row in training],model),'glyphs_absent_from_training':np.flatnonzero(counts==0).tolist(),'seconds':time.monotonic()-start}
    return old.evaluate(result,codes,model)
def main():
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];lengths={name:len(corpus[name]) for name in NAMES}
    source=json.loads((ROOT/'experiments/wand_name_table/report.json').read_text());q=source['members'][0]['tables'][0]['casefold_rank_permutation'];orders=[q,[q.index(v) for v in range(83)]];assert all(sorted(q)==list(range(83)) for q in orders)
    resources=ROOT/'experiments/homophonic_language/resources';receipt=json.loads((resources/'receipt.json').read_text());models={mode:old.build_model(mode) for mode in MODES}
    for mode,model in models.items():assert model['normalized_sha256']==receipt['modes'][mode]['normalized_sha256'] and model['model_sha256']==receipt['modes'][mode]['model_sha256']
    controls=[];rawcontrols=[]
    for i in range(16):
        rename=random.Random(145100+i).sample(range(83),83);raw={name:[rename[c] for c in corpus[name]] for name in NAMES};checks=[info(corpus,raw,q) for q in orders];assert all(c['changed_cells'] and not c['global_code_relabeling_equivalent'] for c in checks);rawcontrols.append(raw);controls.append({'index':i,'permutation':rename,'raw_sha256':digest(raw),'orientations':checks})
    # Fresh random codec/compiled-score fixtures, not target-key fits.
    rng=random.Random(145050);fixture={name:[rng.randrange(83) for _ in range(lengths[name])] for name in NAMES};codec_checks=0
    for p in orders+[random.Random(145060+i).sample(range(83),83) for i in range(64)]:assert decode(encode(fixture,p),p)==fixture;codec_checks+=1036
    score_checks=[]
    for i,(mode,model) in enumerate(models.items()):
        training,_=old.split(fixture);grams,counts,affected,sizes=old.layout(training);mono=old.monogram_table(688,model['unigrams']);s,key,accepted=old.anneal(grams,counts,affected,sizes,model['quad_scores'],mono,model['unigrams'],0,145070+i);re=old.score_segments([key[row] for row in training],model);assert math.isclose(s,re['total'],abs_tol=1e-7) and accepted==0;score_checks.append({'mode':mode,'mapping':key.tolist(),'score':re})
    dependencies=[ROOT/'data/corpus.json',ROOT/'experiments/wand_name_table/report.json',ROOT/'experiments/wand_name_table/audit.json',ROOT/'experiments/homophonic_language/run.py',ROOT/'experiments/homophonic_language/language.py',ROOT/'experiments/homophonic_language/check.py',resources/'receipt.json',resources/'en.txt',resources/'fi.txt',P/'PROTOCOL.md',Path(__file__)]
    report={'status':'RUNNING','orders':orders,'order_hashes':[digest(q) for q in orders],'controls':controls,'preflight':{'codec_cells':codec_checks,'fixture':fixture,'scores':score_checks},'bindings':{str(p.relative_to(ROOT)).replace('\\','/'):sha(p) for p in dependencies},'runtime':{'numpy':np.__version__,'numba':numba.__version__,'executable_sha256':sha(sys.executable)},'modes':{},'actual_fit_count':0,'control_fit_count':0,'calibration_fit_count':0}
    def save():dump(P/'report.json',report)
    save()
    for mi,mode in enumerate(MODES):
        model=models[mode];modeinfo={'alphabet':model['alphabet'],'normalized_sha256':model['normalized_sha256'],'model_sha256':model['model_sha256'],'sanity':old.sanity(model,lengths,145200+mi),'plants':[],'admitted':False};report['modes'][mode]=modeinfo;save()
        if not modeinfo['sanity']['passed']:continue
        for index in range(2):
            planted=plant(model,lengths,mi,index,orders);modeinfo['plants'].append(planted);save()
            if planted['status']!='READY':planted['passed']=False;continue
            fitted=fit(planted['codes'],model,145500+10000*mi+100*index);report['calibration_fit_count']+=1;accuracy=old.accuracies(fitted,planted['codes'],planted['plain']) if fitted['status']=='HEURISTIC_CANDIDATE' else None
            passed=fitted['status']=='HEURISTIC_CANDIDATE' and min(accuracy.values())>=.9 and fitted['training_score']['total']>fitted['constant_baselines']['training_best'] and fitted['suffix_score']['total']>fitted['constant_baselines']['suffix_best'];planted.update(fit=fitted,accuracy=accuracy,passed=passed);save();print(mode,'plant',index,accuracy,'pass',passed,flush=True)
        if len(modeinfo['plants'])!=2 or not all(p['passed'] for p in modeinfo['plants']):modeinfo['gate_failure']='UNAVAILABLE_OR_FAILED_RECOVERY';save();continue
        modeinfo['admitted']=True;modeinfo['datasets']=[]
        for index,raw in enumerate([corpus]+rawcontrols):
            candidates=[]
            for orientation,q in enumerate(orders):
                seed=145900+10000*mi+100*orientation if index==0 else 146500+10000*mi+100*orientation+(index-1);codes=decode(raw,q);fitted=fit(codes,model,seed);candidates.append({'orientation':orientation,'seed':seed,'codes_sha256':digest(codes),'fit':fitted});report['actual_fit_count' if index==0 else 'control_fit_count']+=1
            complete=all(c['fit']['status']=='HEURISTIC_CANDIDATE' for c in candidates);selected=max(range(2),key=lambda k:candidates[k]['fit']['training_score']['total']) if complete else None
            record={'index':index,'raw_sha256':digest(raw),'candidates':candidates,'selected_orientation':selected};modeinfo['datasets'].append(record);save();print(mode,'actual' if index==0 else f'control{index-1}','selected',selected,flush=True)
        if all(d['selected_orientation'] is not None for d in modeinfo['datasets']):
            actual=modeinfo['datasets'][0];score=actual['candidates'][actual['selected_orientation']]['fit']['suffix_score']['total'];others=[d['candidates'][d['selected_orientation']]['fit']['suffix_score']['total'] for d in modeinfo['datasets'][1:]];modeinfo['actual_beats_controls']=sum(score>s for s in others);print(mode,'beats',modeinfo['actual_beats_controls'],'/16',flush=True)
        save()
    report['status']='FINISHED_AWAITING_INDEPENDENT_AUDIT';save();print('FINISHED',report['calibration_fit_count'],report['actual_fit_count'],report['control_fit_count'],flush=True)
if __name__=='__main__':main()
