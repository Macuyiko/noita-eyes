import copy,hashlib,importlib.util,itertools,json,math,random
from collections import Counter
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
spec=importlib.util.spec_from_file_location('independent_counter_model',P.parent/'homophonic_language/check.py');cm=importlib.util.module_from_spec(spec);spec.loader.exec_module(cm)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def encode(rows,C):
    out=[]
    for row in rows:
        previous=None;raw=[]
        for rank in row:
            available=list(C)
            if previous is not None:available.remove(previous)
            previous=available[rank];raw.append(previous)
        out.append(raw)
    return out
def decode(rows,C,F=None):
    assert sorted(C)==list(range(len(C)));out=[]
    for row in rows:
        previous=None;plain=[]
        for value in row:
            available=list(C)
            if previous is not None:available.remove(previous)
            code=available.index(value);plain.append(code if F is None else F[code]);previous=value
        out.append(plain)
    return out
def text(rows,model):return [''.join(model.alphabet[v] for v in row) for row in rows]
def score(rows,model):return model.score(text(rows,model))
def close(expected,actual):
    for key in ('total','markov','monogram_prior','per_character'):assert math.isclose(expected[key],actual[key],abs_tol=1e-6),(key,expected[key],actual[key])
    assert expected['chars']==actual['chars'] and expected['windows']==actual['windows']
def segments(flat,lengths):
    out=[];at=0
    for n in lengths:out.append(flat[at:at+n]);at+=n
    assert at==len(flat);return out
def input_arrays(z,rows):
    assert set(z.files)=={'raw','prev','starts','lengths','windows','pw','ps'};assert sum(map(len,rows))==688;flat=[c for row in rows for c in row];prev=[v for row in rows for v in [-1]+row[:-1]];starts=[];at=0;windows=[]
    for row in rows:
        starts.append(at);windows.extend([list(range(at+i,at+i+4)) for i in range(len(row)-3)]);at+=len(row)
    windows_of=[[] for _ in flat]
    for i,win in enumerate(windows):
        for p in win:windows_of[p].append(i)
    pw=[w+[-1]*(4-len(w)) for w in windows_of];ps=list(map(len,windows_of));assert z['raw'].tolist()==flat and z['prev'].tolist()==prev and z['starts'].tolist()==starts and z['lengths'].tolist()==list(map(len,rows)) and z['windows'].tolist()==windows and z['pw'].tolist()==pw and z['ps'].tolist()==ps
def verify_fit(fit,meta,z,M,rows,model):
    assert set(meta)=={'input_npz','input_sha256','model_npz','model_sha256','fit_seed','restarts','proposals','seconds'} and meta['restarts']==16 and meta['proposals']==1000000 and meta['seconds']==600;input_arrays(z,rows);assert set(M.files)=={'quad','p1','mono'} and fit['status']=='HEURISTIC_CANDIDATE' and len(fit['profiles'])==16;assert np.allclose(M['p1'],[model.p1[c] for c in model.alphabet],atol=1e-14);assert M['mono'].shape==(len(model.alphabet),689)
    for i,p in enumerate(fit['profiles']):
        assert p['restart']==i and p['seed']==meta['fit_seed']+i and p['proposals']==1000000 and sorted(p['C'])==list(range(83)) and len(p['F'])==83 and all(0<=c<len(model.alphabet) for c in p['F']) and p['key_sha256']==digest({'C':p['C'],'F':p['F']});recomputed=score(decode(rows,p['C'],p['F']),model);close(p['score'],recomputed);assert math.isclose(p['kernel_best_score'],recomputed['total'],abs_tol=1e-5);assert len(p['attempts_by_class'])==len(p['accepted_by_class'])==4 and sum(p['attempts_by_class'])==1000000 and all(0<=a<=b for a,b in zip(p['accepted_by_class'],p['attempts_by_class']))
    selected=max(range(16),key=lambda i:fit['profiles'][i]['score']['total']);assert fit['selected_profile']==selected;return fit['profiles'][selected]
def verify_sources(src,models):
    cells=0
    for mi,mode in enumerate(cm.MODES):
        model=models[mode];lookup={c:i for i,c in enumerate(model.alphabet)};values=[lookup[c] for c in model.text];meta=src['models'][mode];assert meta['normalized_sha256']==model.normalized_sha256 and meta['alphabet']==model.alphabet;san=meta['sanity'];reserved=values[7*len(values)//10:8*len(values)//10];true_rows=segments(reserved[:1036],src['lengths']);close(san['reserved_text_score'],score(true_rows,model));constants=[score([[c]*n for n in src['lengths']],model)['total'] for c in range(len(model.alphabet))];assert np.allclose(constants,san['constant_scores'],atol=1e-7);rngnp=np.random.default_rng(156800+mi);p1=[model.p1[c] for c in model.alphabet];rand=[rngnp.choice(len(model.alphabet),n,p=p1).tolist() for n in src['lengths']];close(san['independent_unigram_score'],score(rand,model));assert san['passed']==(score(true_rows,model)['total']>max(max(constants),score(rand,model)['total']))
        for index,s in enumerate(src['sources'][mode]):
            offset=(18000,19500)[index];plain=segments(values[8*len(values)//10+offset:8*len(values)//10+offset+1036],src['lengths']);assert plain==s['plain'];freq=Counter(v for row in plain for v in row);groups=[2 if freq[c] else 0 for c in range(len(model.alphabet))]
            while sum(groups)<82:chosen=max(freq,key=lambda c:(freq[c]/(groups[c]+1),-c));groups[chosen]+=1
            rng=random.Random(156001+10000*mi+index);ranks=list(range(82));rng.shuffle(ranks);F=[0]*83;pools=[];at=0
            for c,n in enumerate(groups):
                pool=ranks[at:at+n];pools.append(pool)
                for v in pool:F[v]=c
                at+=n
            C=list(range(83));rng.shuffle(C);codes=[[rng.choice(pools[c]) for c in row] for row in plain];raw=encode(codes,C);assert s['C']==C and s['F']==F and s['codes']==codes and s['raw']==raw and s['groups']==groups and s['key_sha256']==digest([C,F]) and s['raw_sha256']==digest(raw);assert decode(raw,C)==codes and decode(raw,C,F)==plain
            rename=list(range(83));random.Random(156100+10000*mi+index).shuffle(rename);newC=[rename[v] for v in C];changed=[[rename[v] for v in row] for row in raw];assert s['rename']==rename and s['renamed_C']==newC and s['renamed_raw']==changed and s['renamed_key_sha256']==digest([newC,F]) and s['renamed_raw_sha256']==digest(changed) and decode(changed,newC,F)==plain
            assert s['full_raw_coverage']==len({v for row in raw for v in row}) and s['prefix_raw_coverage']==len({v for row in raw for v in row[:2*len(row)//3]}) and s['observed_code_labels']==len({v for row in codes for v in row})
            for rows in (raw,changed):assert sum(map(len,rows))==1036 and all(all(a!=b for a,b in zip(row,row[1:])) for row in rows);cells+=1036
    return cells
def mechanics(src):
    tiny=0
    for n in (3,4,5):
        for C in itertools.permutations(range(n)):
            inverse={c:i for i,c in enumerate(C)}
            for first in range(n):
                for rest in itertools.product(range(n-1),repeat=2):
                    codes=[[first]+list(rest)];raw=encode(codes,list(C));algebra=[inverse[raw[0][0]]]+[inverse[c]-int(inverse[prev]<inverse[c]) for prev,c in zip(raw[0],raw[0][1:])];assert algebra==codes[0] and decode(raw,list(C))==codes;tiny+=1
    assert src['mechanics']['tiny_codewords']==tiny==10536 and len(src['mechanics']['full_fixtures'])==64
    for i,f in enumerate(src['mechanics']['full_fixtures']):
        rng=random.Random(156700+i);C=list(range(83));rng.shuffle(C);codes=[[(82 if i==0 else rng.randrange(83))]+[rng.randrange(82) for _ in range(n-1)] for n in src['lengths']];raw=encode(codes,C);assert f['C']==C and f['codes_sha256']==digest(codes) and f['raw_sha256']==digest(raw) and decode(raw,C)==codes
    assert src['mechanics']['full_codec_cells']==66304
def native_trace(src,model,rows):
    path=P/'native_trace.npz';assert sha(path)==src['trace_sha256'];z=np.load(path);assert z['trial_C'].shape==z['trial_F'].shape==z['state_C'].shape==z['state_F'].shape==(512,83);C=z['initial_C'].tolist();F=z['initial_F'].tolist();previous_score=score(decode(rows,C,F),model)['total'];assert math.isclose(float(z['initial_score']),previous_score,abs_tol=1e-6);best=previous_score;kinds=set();accepts=0;rejected=0
    for i,record in enumerate(z['trace_scores']):
        TC=z['trial_C'][i].tolist();TF=z['trial_F'][i].tolist();kind=int(record[4]);kinds.add(kind);positions=[j for j,(a,b) in enumerate(zip(C,TC)) if a!=b]
        if kind==0:
            assert TC==C;changed=[j for j,(a,b) in enumerate(zip(F,TF)) if a!=b];assert len(changed)<=2
            if len(changed)==2:a,b=changed;expected=F[:];expected[a],expected[b]=expected[b],expected[a];assert TF==expected
        else:
            assert len(positions)==2;a,b=positions;expected=C[:];expected[a],expected[b]=expected[b],expected[a];assert TC==expected
            if kind==1:assert b-a==1 and TF==F
            elif kind==2:assert TF==F
            else:
                assert kind==3 and a>=1 and b-a>1;expected=F[:];expected[a-1],expected[b-1]=expected[b-1],expected[a-1];expected[a],expected[b]=expected[b],expected[a];assert TF==expected
        trial=score(decode(rows,TC,TF),model)['total'];assert math.isclose(record[0],trial-previous_score,abs_tol=1e-6);temperature=15*math.exp(math.log(.5/15)*i/511);take=record[0]>=0 or record[2]<math.exp(record[0]/temperature);assert record[1]==int(take)
        if record[0]>=0:assert record[2]==-1
        else:assert 0<=record[2]<1
        if take:C,F=TC,TF;previous_score=trial;accepts+=1
        else:rejected+=1
        assert z['state_C'][i].tolist()==C and z['state_F'][i].tolist()==F and math.isclose(record[3],previous_score,abs_tol=1e-6);best=max(best,previous_score)
    assert kinds=={0,1,2,3} and accepts>0 and rejected>0 and math.isclose(float(z['best_score']),best,abs_tol=1e-6) and math.isclose(score(decode(rows,z['best_C'].tolist(),z['best_F'].tolist()),model)['total'],best,abs_tol=1e-6);return {'attempts':512,'accepted':accepts,'rejected':rejected,'classes':sorted(kinds)}
class Arrays(dict):
    @property
    def files(self):return list(self)
def main():
    src=json.loads((P/'sources.json').read_text(encoding='utf8'));assert src['status']=='ALL_SOURCES_AND_NATIVE_MECHANICS_READY'
    for relative,wanted in src['bindings'].items():assert sha(ROOT/relative)==wanted
    actual=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert src['names']==list(actual) and src['lengths']==[len(v) for v in actual.values()] and sum(src['lengths'])==1036;old_engine=(P/'engine.py').read_bytes().replace(b'1.0 if take else 0.0',b'float(take)');assert hashlib.sha256(old_engine).hexdigest()=='ea437036cadec44630bd429350387cc5f086dc44bc31a71f00c120c099799215'
    models={mode:cm.ScalarModel(mode) for mode in cm.MODES};source_cells=verify_sources(src,models);mechanics(src);trace_rows=[row[:2*len(row)//3] for row in src['sources']['en_space'][0]['raw']];trace=native_trace(src,models['en_space'],trace_rows)
    for mode,meta in src['models'].items():
        mp=P/(mode+'_model.npz');assert meta['model_npz_sha256']==sha(mp);M=np.load(mp);assert hashlib.sha256(M['quad'].astype('<f8').tobytes()+M['p1'].astype('<f8').tobytes()).hexdigest()==meta['model_sha256'];model=models[mode]
        for c,letter in enumerate(model.alphabet):
            for n in range(689):expected=0 if n==0 else -n*math.log(n/(688*model.p1[letter]));assert math.isclose(M['mono'][c,n],expected,abs_tol=1e-9)
    summaries=[];payloads=[];model=models['en_space'];truth=src['sources']['en_space'][0]
    for kind in ('original','conjugate'):
        stem='en_space_0_'+kind;ip=P/(stem+'_input.json');fp=P/(stem+'_fit.json');meta=json.loads(ip.read_text());fit=json.loads(fp.read_text());assert meta['fit_seed']==156900 and fit['input_metadata_sha256']==sha(ip) and fit['input_npz_sha256']==meta['input_sha256']==sha(P/meta['input_npz']) and fit['model_npz_sha256']==meta['model_sha256']==sha(P/meta['model_npz']) and fit['engine_sha256']==sha(P/'engine.py') and fit['worker_sha256']==sha(P/'worker.py');z=np.load(P/meta['input_npz']);M=np.load(P/meta['model_npz']);raw=truth['raw'] if kind=='original' else truth['renamed_raw'];prefix=[row[:2*len(row)//3] for row in raw];selected=verify_fit(fit,meta,z,M,prefix,model);payloads.append((fit,meta,z,M,prefix,model));plain=decode(raw,selected['C'],selected['F']);cuts=[2*len(row)//3 for row in raw];train=[row[:cut] for row,cut in zip(plain,cuts)];suffix=[row[cut:] for row,cut in zip(plain,cuts)];train_correct=sum(a==b for row,expected,cut in zip(plain,truth['plain'],cuts) for a,b in zip(row[:cut],expected[:cut]));suffix_correct=sum(a==b for row,expected,cut in zip(plain,truth['plain'],cuts) for a,b in zip(row[cut:],expected[cut:]));train_score=score(train,model);suffix_score=score(suffix,model);constants_train=max(score([[c]*len(row) for row in train],model)['total'] for c in range(len(model.alphabet)));constants_suffix=max(score([[c]*len(row) for row in suffix],model)['total'] for c in range(len(model.alphabet)));passed=train_correct/688>=.9 and suffix_correct/348>=.9 and train_score['total']>constants_train and suffix_score['total']>constants_suffix
        summaries.append({'kind':kind,'prefix_characters_correct':train_correct,'suffix_characters_correct':suffix_correct,'prefix_accuracy':train_correct/688,'suffix_accuracy':suffix_correct/348,'gate':passed,'training_score':train_score,'suffix_score':suffix_score,'constant_training_best':constants_train,'constant_suffix_best':constants_suffix,'source_truth_training_score':score([row[:cut] for row,cut in zip(truth['plain'],cuts)],model),'source_truth_suffix_score':score([row[cut:] for row,cut in zip(truth['plain'],cuts)],model),'frozen_full_text':text(plain,model),'selected_profile':fit['selected_profile'],'selected_key_sha256':selected['key_sha256'],'fit_sha256':sha(fp),'seconds':fit['seconds']})
    unrun=0
    for mode in cm.MODES:
        for index in range(2):
            for kind in ('original','conjugate'):
                if mode=='en_space' and index==0:continue
                assert not (P/(mode+'_'+str(index)+'_'+kind+'_fit.json')).exists();unrun+=1
    damages=0;fit,meta,z,M,rows,model=payloads[0]
    for mode in range(3):
        bad=copy.deepcopy(fit);wrong=Arrays({k:z[k].copy() for k in z.files})
        if mode==0:
            profile=bad['profiles'][0];code=profile['C'].index(rows[0][0]);profile['F'][code]=(profile['F'][code]+1)%len(model.alphabet);profile['key_sha256']=digest({'C':profile['C'],'F':profile['F']})
        elif mode==1:bad['profiles'][0]['score']['total']+=1
        else:wrong['raw']=np.append(wrong['raw'],0)
        try:verify_fit(bad,meta,wrong,M,rows,model)
        except AssertionError:damages+=1
    assert damages==3;passed=all(s['gate'] for s in summaries);out={'status':'FIRST_PAIR_PASSED_REMAINING_REQUIRED' if passed else 'FAILED_FIRST_UNKNOWN_ORDER_OMISSION_PAIR','summaries':summaries,'actual_fits':0,'remaining_fits_unrun':unrun,'saved_restart_profiles':32,'total_attempts':32000000,'all_prepared_source_cells_checked':source_cells,'mechanics_full_cells_checked':src['mechanics']['full_codec_cells'],'tiny_codewords_checked':10536,'native_trace_audit':trace,'damage_cases':damages,'sources_sha256':sha(P/'sources.json'),'engine_sha256':sha(P/'engine.py'),'worker_sha256':sha(P/'worker.py'),'checker_sha256':sha(Path(__file__)),'counter_scorer_sha256':sha(P.parent/'homophonic_language/check.py'),'compile_fix':{'original_engine_sha256':hashlib.sha256(old_engine).hexdigest(),'scope':'Only float(bool) trace serialization replaced by equivalent conditional; no acceptance/model/input change.'},'scope':'Fresh order/map/carrier keys on previously exposed language passages; independent physical deletion/scalar LM/512trial-and-current caches/32restart snapshots and frozen predictions, not every32millionproposal/global optimum or historical mechanism. No actual Eyes fit.'};(P/'audit.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n',encoding='utf8');small={k:v for k,v in out.items() if k!='summaries'};small['summaries']=[{k:v for k,v in s.items() if k not in ('frozen_full_text','training_score','suffix_score','source_truth_training_score','source_truth_suffix_score')} for s in summaries];print(json.dumps(small,indent=2))
if __name__=='__main__':main()
