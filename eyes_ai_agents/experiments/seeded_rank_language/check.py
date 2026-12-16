"""Independent finite-deck, scalar LM and frozen-scan sample audit."""
from collections import Counter
import copy
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import random
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';MODES=['en_space','en_letters','fi_space','fi_letters'];NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5']
spec=importlib.util.spec_from_file_location('n111_scalar_lm',ROOT/'experiments/homophonic_language/check.py');S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def seed(label):return int.from_bytes(hashlib.sha256(('N111|'+label).encode()).digest()[:8],'big')
def deck(s,orientation=0):
    state=s;bag=list(range(83));out=[]
    while bag:
        state=state*16807%2147483647;i=int(float(len(bag))*(float(state)*4.656612875e-10));out.append(bag[i]);bag[i]=bag[-1];bag.pop()
    return out if orientation==0 else out[::-1]
def literal_codes(rows,initial,allow_zero=False):
    out=[]
    for row in rows:
        d=list(initial);word=[]
        for c in row:
            p=d.index(c);assert allow_zero or p>0;word.append(p-1);d.pop(p);d.insert(0,c)
        out.append(word)
    return out
def split(values,lengths):
    out=[];at=0
    for n in lengths:out.append(values[at:at+n]);at+=n
    assert at==len(values);return out
def render(rows,key,alphabet):return [''.join(alphabet[int(key[v])] for v in row) for row in rows]
def matches(a,b):
    for key in ['total','markov','monogram_prior','per_character']:assert math.isclose(a[key],b[key],abs_tol=1e-6),(key,a[key],b[key])
    assert a['chars']==b['chars'] and a['windows']==b['windows']
def scalar_numeric(rows,key,quad,p):
    decoded=[[int(key[v]) for v in row] for row in rows];counts=Counter(v for row in decoded for v in row);N=sum(map(len,decoded));terms=[];size=len(p)
    for row in decoded:
        for j in range(len(row)-3):
            code=0
            for c in row[j:j+4]:code=code*size+c
            terms.append(float(quad[code]))
    return math.fsum(terms)-math.fsum(n*math.log(n/(N*p[v])) for v,n in counts.items())
def model_table(pos,ids,rows):
    # Independent vectorized removal-count construction, not native bit popcounts.
    initial=pos[ids//2].T.astype(np.int16,order='C');reverse=ids%2==1;initial[:,reverse]=82-initial[:,reverse];columns=[]
    for row in rows:
        last={}
        for j,c in enumerate(row):
            if c in last:p=np.full(len(ids),sum(when>last[c] for when in last.values()),dtype=np.int16)
            else:
                seen=list(last);before=(initial[np.array(seen,dtype=np.int64)]<initial[c][None,:]).sum(axis=0,dtype=np.int16) if seen else np.zeros(len(ids),dtype=np.int16);p=len(seen)+initial[c]-before
            assert np.all((p>=1)&(p<83));columns.append((p-1).astype(np.uint8));last[c]=j
    return np.stack(columns).T.copy(order='C')
def reproduce_plant(model,lengths,headers,mode,i):
    offset=[18000,21000][i];text=model.text[8*len(model.text)//10+offset:8*len(model.text)//10+offset+1027];assert len(text)==1027;lookup={c:j for j,c in enumerate(model.alphabet)};values=[lookup[c] for c in text];plain=split(values,lengths);freq=Counter(values);groups={c:1 for c in sorted(freq)}
    while sum(groups.values())<82:
        possible=[c for c in groups if groups[c]<freq[c]];c=max(possible,key=lambda c:(freq[c]/(groups[c]+1),-c));groups[c]+=1
    keyseed=seed(f'{mode}|homophones|plant{i}');rng=random.Random(keyseed);labels=list(range(82));rng.shuffle(labels);mapping=[-1]*82;pools={};at=0
    for char in sorted(groups):
        g=groups[char];pools[char]=labels[at:at+g];at+=g
        for v in pools[char]:mapping[v]=char
    ds=seed(f'{mode}|deck|plant{i}')%65535+1;orientation=seed(f'{mode}|orientation|plant{i}')%2;initial=deck(ds,orientation);carrierseed=seed(f'{mode}|carrier|plant{i}');rng=random.Random(carrierseed);rows=[];codes=[]
    for word in plain:
        d=list(initial);row=[];ranks=[]
        for char in word:c=rng.choice(pools[char]);card=d.pop(c+1);d.insert(0,card);row.append(card);ranks.append(c)
        rows.append(row);codes.append(ranks)
    assert literal_codes(rows,initial)==codes
    return dict(status='KNOWN_PLANT',plain=plain,raw_rows=rows,headers=headers,raw_full_rows=[[h]+r for h,r in zip(headers,rows)],rank_codes=codes,mapping=mapping,deck_seed=ds,orientation=orientation,initial_deck=initial,key_sha256=digest(dict(deck_seed=ds,orientation=orientation,mapping=mapping)),homophone_seed=keyseed,carrier_seed=carrierseed,prose_offset=offset,raw_coverage=len({v for r in rows for v in r}),rank_coverage=len({v for r in codes for v in r}),carrier_retries=0,coverage_conditioning=False)
def payload(data,source,mode,name,cuts):
    assert set(data)=={'raw_prefixes','positions_npy','positions_sha256','model_npz','model_json','mode','seed'} and data['raw_prefixes']==[r[:c] for r,c in zip(source['raw_rows'],cuts)] and sum(map(len,data['raw_prefixes']))==679
    assert data['mode']==mode and data['seed']==seed(f'{mode}|fit|{name}')&0x7fffffff and Path(data['positions_npy'])==OUT/'seed_positions.npy' and sha(data['positions_npy'])==data['positions_sha256']
    assert Path(data['model_npz'])==OUT/'models'/f'{mode}.npz' and Path(data['model_json'])==OUT/'models'/f'{mode}.json'
def reject(fn):
    try:fn()
    except (AssertionError,KeyError,IndexError,ValueError):return
    raise AssertionError('Damaged actual artifact accepted')
def main():
    prep=read(OUT/'preparation.json');pre=read(OUT/'preflight.json');binding=read(OUT/'bindings.json');index=read(OUT/'index.json');mechanical=read(OUT/'codec_preflight.json')
    assert sha(OUT/'bindings.json')==index['bindings_sha256'] and sha(OUT/'preparation.json')==binding['preparation_sha256']==pre['preparation_sha256'] and sha(OUT/'preflight.json')==binding['preflight_sha256'] and sha(OUT/'codec_preflight.json')==prep['codec_preflight_sha256']
    for source,key in [(prep,'hashes'),(pre,'code'),(binding,'code'),(mechanical,'hashes')]:
        for f,h in source[key].items():assert sha(HERE/f)==h
    derivation=read(HERE/'derivation.json');old=ROOT/'experiments/factoradic_language'
    for f,h in derivation['source_hashes'].items():assert sha(old/f)==h
    for f,h in derivation['outputs'].items():assert sha(HERE/f)==h
    assert sha(HERE/'bootstrap.py')==derivation['bootstrap_sha256']
    for f,h in binding['models'].items():assert sha(OUT/'models'/f)==h==sha(old/'results/models'/f)
    assert sha(OUT/'seed_positions.npy')==mechanical['positions_file_sha256']==binding['positions_sha256'];pos=np.load(OUT/'seed_positions.npy',allow_pickle=False);assert pos.shape==(65535,83)
    for ds in range(1,65536):
        d=deck(ds);assert pos[ds-1].tolist()==[d.index(v) for v in range(83)]
    # Reconstruct all numerical preflight inputs and check retained deltas,
    # warm scores, complete small-table maxima and native-score-vector digest.
    rng=np.random.default_rng(20261103111);assert len(pre['cases'])==128
    for i,r in enumerate(pre['cases']):
        size=int(rng.integers(3,8));p=rng.random(size)+.1;p/=sum(p);weights=rng.random((size**3,size))+.1;weights/=weights.sum(axis=1)[:,None];quad=np.log(weights).ravel();rows=[rng.integers(0,82,size=n,dtype=np.int64) for n in [12,15,17]];key=rng.integers(0,size,size=82,dtype=np.int64);key[1]=(key[0]+1)%size;oldkey=key.copy();first=int(rng.integers(82));second=next(j for j in range(82) if key[j]!=key[first]) if i%2 else -1;new=int(key[second]) if second>=0 else (int(key[first])+1)%size;changed=key.copy();changed[first]=new
        if second>=0:changed[second]=key[first]
        before=scalar_numeric(rows,key,quad,p);after=scalar_numeric(rows,changed,quad,p);assert math.isclose(before,r['before'],abs_tol=1e-7) and math.isclose(after,r['after'],abs_tol=1e-7) and math.isclose(r['delta'],after-before,abs_tol=1e-7) and math.isclose(r['cached'],after,abs_tol=1e-7) and math.isclose(r['warm_score'],before,abs_tol=1e-7)
        table=rng.integers(0,82,size=(int(rng.integers(7,32)),44),dtype=np.uint8);assert r['input_sha256']==digest(dict(rows=[a.tolist() for a in rows],key=oldkey.tolist(),quad=quad.tolist(),p=p.tolist(),table=table.tolist(),first=first,second=second,new=new));N=44;mono=np.zeros((size,N+1));nn=np.arange(1,N+1,dtype=np.float64);mono[:,1:]=-nn[None,:]*np.log(nn[None,:]/(N*p[:,None]));windows=list(range(0,9))+list(range(12,24))+list(range(27,41));ordered=[]
        for row in table:
            counts=Counter(int(key[v]) for v in row);value=0.
            for j in windows:
                code=0
                for v in row[j:j+4]:code=code*size+int(key[v])
                value+=float(quad[code])
            for v in range(size):value+=float(mono[v,counts[v]])
            assert math.isclose(value,scalar_numeric([row[:12],row[12:27],row[27:]],key,quad,p),abs_tol=1e-7);ordered.append(value)
        assert hashlib.sha256(np.array(ordered,dtype=np.float64).tobytes()).hexdigest()==r['scan_scores_sha256'] and int(np.argmax(ordered))==r['scan_max']
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==prep['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';raw=[read(corpus)['full'][n] for n in NAMES];lengths=[len(r)-1 for r in raw];cuts=[2*len(r)//3-1 for r in raw];assert sum(map(len,raw))==1036 and lengths==prep['lengths'] and cuts==prep['training_body_cuts']
    assert sha(ROOT/'experiments/homophonic_language/language.py')==prep['normalizer_sha256']
    for lang,h in prep['resources'].items():assert sha(ROOT/f'experiments/homophonic_language/resources/{lang}.txt')==h
    assert sha(ROOT/'experiments/factoradic_walk/results/report.json')==prep['N98_report_sha256'];n98=read(ROOT/'experiments/factoradic_walk/results/report.json');models={};sources={};baselines={};plantcells=0
    for mode in MODES:
        lm=S.ScalarModel(mode);models[mode]=lm;meta=read(OUT/'models'/f'{mode}.json');assert meta['alphabet']==lm.alphabet and meta['normalized_sha256']==lm.normalized_sha256;baselines[mode]={part:max(lm.score([char*n for n in shape])['total'] for char in lm.alphabet) for part,shape in [('training',cuts),('suffix',[n-c for n,c in zip(lengths,cuts)])]}
        for i in range(2):s=read(OUT/mode/f'plant{i}/source.json');assert s==reproduce_plant(lm,lengths,[r[0] for r in raw],mode,i);sources[mode,f'plant{i}']=s;plantcells+=1027
        s=read(OUT/mode/'actual/source.json');assert s['raw_rows']==[r[1:] for r in raw] and s['headers']==[r[0] for r in raw];sources[mode,'actual']=s
        for i,c in enumerate(n98['controls']):
            s=read(OUT/mode/f'control{i}/source.json');assert s['raw_rows']==[r[1:] for r in c['rows']] and s['raw_sha256']==digest(c['rows']);sources[mode,f'control{i}']=s
    records=[];scans_checked=0;scan_samples=0;phasekeys=0
    for path,h in index['result_hashes'].items():
        mode,name=path.split('/');folder=OUT/path;assert sha(folder/'result.json')==h;r=read(folder/'result.json');fit=r['fit'];source=sources[mode,name];data=read(folder/'input.json');payload(data,source,mode,name,cuts);assert sha(folder/'input.json')==binding['inputs'][path] and sha(folder/'source.json')==binding['sources'][path] and all(sha(folder/f)==v for f,v in r['hashes'].items()) and fit==json.loads((folder/'stdout.txt').read_text()) and fit['input_sha256']==sha(folder/'input.json') and all(sha(HERE/f)==v for f,v in fit['code'].items())
        assert r['exitcode']==0 and r['reaped'] and not r['kill_requested'] and r['parent_deadline']==660 and fit['runtime']==dict(numpy='2.2.6',numba='0.61.2') and fit['status']=='HEURISTIC_CANDIDATE' and len(fit['macros'])==16 and len(fit['phases'])==32 and not fit['global_optimum']
        openings={row[0] for row in data['raw_prefixes']};tops=np.argmin(pos,axis=1);bottoms=np.argmax(pos,axis=1);expected_ids=np.array([2*i+o for i in range(65535) for o,v in enumerate([tops[i],bottoms[i]]) if int(v) not in openings],dtype=np.int64);ids=np.load(folder/'valid_candidate_indices.npy',allow_pickle=False);assert np.array_equal(ids,expected_ids) and sha(folder/'valid_candidate_indices.npy')==fit['valid_candidate_indices_sha256'] and len(ids)==fit['valid_candidates'];table=model_table(pos,ids,data['raw_prefixes']);assert hashlib.sha256(memoryview(table)).hexdigest()==fit['table_sha256'];lm=models[mode];scores=[]
        for phase in fit['phases']:
            qid=phase['candidate_index'];assert phase['deck_seed']==qid//2+1 and phase['orientation']==qid%2;key=phase['mapping'];assert len(key)==82 and all(0<=v<len(lm.alphabet) for v in key) and digest(key)==phase['map_sha256'];classes=literal_codes(data['raw_prefixes'],deck(phase['deck_seed'],phase['orientation']));expected=lm.score(render(classes,key,lm.alphabet));matches(expected,phase['training_score']);scores.append(phase['training_score']['total']);phasekeys+=1
        for mi,macro in enumerate(fit['macros']):
            restart,number=divmod(mi,4);letter,seedphase=fit['phases'][2*mi:2*mi+2];assert (macro['restart'],macro['macro'],macro['anneal_seed'],macro['proposals'])==(restart,number,data['seed']+16*restart+number,250000) and 0<=macro['accepted']<=250000 and letter['phase']=='letter' and seedphase['phase']=='seed' and letter['mapping']==seedphase['mapping'];key=seedphase['mapping'];vector=folder/macro['scan_file'];assert sha(vector)==macro['scan_sha256'];values=np.load(vector,allow_pickle=False)['scores'];best=int(np.argmax(values));assert len(values)==len(ids)==macro['valid_candidates'] and best==macro['scan_max_row'] and float(values[best])==macro['scan_max_score'] and int(ids[best])==seedphase['candidate_index'] and letter['candidate_index']==macro['initial_candidate_index']
            if number==0:
                rng0=np.random.default_rng(data['seed']+restart);initial=rng0.choice(len(lm.alphabet),size=82,p=np.load(data['model_npz'],allow_pickle=False)['unigrams']).tolist();row0=int(rng0.integers(len(ids)));assert macro['initial_map_sha256']==digest(initial) and macro['initial_candidate_index']==int(ids[row0])
            else:assert macro['initial_map_sha256']==fit['phases'][2*mi-1]['map_sha256'] and macro['initial_candidate_index']==fit['phases'][2*mi-1]['candidate_index']
            rngsample=random.Random(int.from_bytes(hashlib.sha256(f'N111|scan-audit|{mode}|{name}|{restart}|{number}'.encode()).digest()[:8],'big'));sample=set(rngsample.sample(range(len(ids)),256));sample.add(best);sample.add(int(np.searchsorted(ids,macro['initial_candidate_index'])))
            if 'plain' in source:sample.add(int(np.searchsorted(ids,2*(source['deck_seed']-1)+source['orientation'])))
            for idx in sorted(sample):
                text=render(split(table[idx],cuts),key,lm.alphabet);value=lm.score(text)['total'];assert math.isclose(value,float(values[idx]),abs_tol=1e-6);scan_samples+=1
            scans_checked+=1
        bestphase=max(range(32),key=lambda i:scores[i]);assert bestphase==fit['selected_phase'] and fit['selected']==fit['phases'][bestphase];selected=fit['selected'];codes=literal_codes(source['raw_rows'],deck(selected['deck_seed'],selected['orientation']));decoded=render(codes,selected['mapping'],lm.alphabet);prefix=[row[:c] for row,c in zip(decoded,cuts)];suffix=[row[c:] for row,c in zip(decoded,cuts)];e=r['evaluation'];matches(lm.score(prefix),e['training_score']);matches(lm.score(suffix),e['suffix_score']);assert e['frozen_body_text']==dict(zip(NAMES,decoded)) and e['training_text']==dict(zip(NAMES,prefix)) and e['suffix_text']==dict(zip(NAMES,suffix));assert all(math.isclose(e['constant_baselines'][k],v,abs_tol=1e-6) for k,v in baselines[mode].items())
        truthtext=[''.join(lm.alphabet[v] for v in row) for row in source['plain']];correct=[sum(a==b for row,want,c in zip(decoded,truthtext,cuts) for a,b in zip(row[:c],want[:c])),sum(a==b for row,want,c in zip(decoded,truthtext,cuts) for a,b in zip(row[c:],want[c:]))];gate=correct[0]>=.9*679 and correct[1]>=.9*348 and e['suffix_score']['total']>baselines[mode]['suffix'];assert e['correct']==correct and e['totals']==[679,348] and gate==e['recovery_gate'];truthprefix=lm.score([row[:c] for row,c in zip(truthtext,cuts)]);truthsuffix=lm.score([row[c:] for row,c in zip(truthtext,cuts)]);records.append(dict(case=path,correct=correct,gate=gate,selected_seed=selected['deck_seed'],selected_orientation=selected['orientation'],true_seed=source['deck_seed'],true_orientation=source['orientation'],key_sha256=digest(dict(deck_seed=selected['deck_seed'],orientation=selected['orientation'],mapping=selected['mapping'])),prefix_score=e['training_score']['total'],suffix_score=e['suffix_score']['total'],known_true_prefix=truthprefix['total'],known_true_suffix=truthsuffix['total'],valid_candidates=len(ids),seconds=r['elapsed_seconds']))
    assert index['performed']==['en_space/plant0','en_space/plant1'] and index['performed_fits']==2 and len(index['unrun'])==74 and not index['first_stage_passed'] and not any(v['admitted'] for v in index['modes'].values()) and not index['meaning_claim'] and not index['solution_claim'];assert all(not r['gate'] for r in records)
    for n in pre['negatives']:
        folder=OUT/'preflight_negatives'/n['kind'];assert n['exitcode']!=0 and sha(folder/'input.json')==n['input_sha256'] and sha(folder/'stderr.txt')==n['stderr_sha256'] and not (folder/'events.jsonl').exists()
    source=sources['en_space','plant0'];data=read(OUT/'en_space/plant0/input.json');bad=copy.deepcopy(data);bad['known_mapping']=[0]*82;reject(lambda:payload(bad,source,'en_space','plant0',cuts));bad=copy.deepcopy(data);bad['raw_prefixes'][0].append(0);reject(lambda:payload(bad,source,'en_space','plant0',cuts));sample=read(OUT/'en_space/plant0/result.json')['fit']['phases'][0];badscore=dict(sample['training_score'],total=sample['training_score']['total']+1);reject(lambda:matches(sample['training_score'],badscore))
    audit=dict(status='PASS',checker_sha256=sha(__file__),scalar_checker_sha256=sha(ROOT/'experiments/homophonic_language/check.py'),index_sha256=sha(OUT/'index.json'),all65535seed_decks_recomputed=True,numerical_preflight_cases=128,plant_body_cells=plantcells,phase_keys_checked=phasekeys,full_candidate_code_tables_recomputed=2,scan_vectors_argmax_checked=scans_checked,scalar_scan_samples=scan_samples,damaged_artifacts_rejected=3,records=records,limitation='No supplied target key; two fresh positive gates failed. Independent literal phase winners/full rank tables/scalar scan samples/selection/source checks, not every full scan entry or rejected anneal proposal/global optimum. Sixother plants and68actual/control fits unrun, not excluded.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit))
if __name__=='__main__':main()
