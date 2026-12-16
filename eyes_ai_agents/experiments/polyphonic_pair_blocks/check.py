import hashlib,json,sys
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from audit_helpers import source_counts,validate,backwards
from experiments.polyphonic_viterbi.reference import decode as reference
from experiments.numeric_middle_deck.run import model
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_bytes());assert r['terminal']
assert r['corpus_sha256']==sha((ROOT/'data/corpus.json').read_bytes())
lengths=list(map(len,json.loads((ROOT/'data/corpus.json').read_bytes())['full'].values()));assert sum(lengths)==1036
for name,h in r['dependencies'].items():assert sha((ROOT/name).read_bytes())==h
for name,h in r['initial_preflight']['preserved_hashes'].items():assert sha((P/name).read_bytes())==h
assert r['initial_preflight']['status']=='INVALID_SETUP'
assert len(r['fixtures'])==12
toytrials=0
for fixture in r['fixtures']:
    n=fixture['n'];rows=[[0]*n];key=fixture['initial'];quad=np.array(fixture['quad']);probs=np.array(fixture['probs'])
    initial=list(key);trials=[]
    for a in range(3):
        for b in range(3):
            trial=list(key);trial[:2]=[a,b];decoded=reference(rows,trial,quad,3,probs)
            assert abs(decoded['markov']-backwards(rows[0],trial,quad,3))<1e-10
            trials.append(decoded['total'])
    assert max(abs(a-b) for a,b in zip(trials,fixture['candidate_scores']))<1e-9
    assert abs(max(trials)-fixture['score'])<1e-9
    assert sorted(fixture['order'])==list(range(83)) and fixture['counts']==[9]*83
    for c,pair in zip(fixture['order'],fixture['chosen']):key[2*c:2*c+2]=pair
    assert key==fixture['result'] and key[2:]==initial[2:]
    assert all(b>=a-1e-9 for a,b in zip(fixture['curve'],fixture['curve'][1:]))
    assert abs(reference(rows,key,quad,3,probs)['total']-fixture['score'])<1e-9
    toytrials+=9
summary=[];endkeys=0;updates=0;trials=0;sourcegrams={}
for li,lang in enumerate(('en','fi')):
    m=model(lang);assert all(m[k]==r['sources'][lang][k] for k in r['sources'][lang])
    values,probs,scoregram,cache=source_counts(lang,m,sha)
    if lang=='fi':assert len(values[9*len(values)//10:])==15548
    for i,(p,f) in enumerate(zip(r['plants'][lang],r['fits'][lang])):
        assert p['seed']==300001+1000*li+i and p['offset']==15000+3000*i and p['reserve_start_fraction']=='.8'
        expected=values[8*len(values)//10+p['offset']:8*len(values)//10+p['offset']+1036]
        assert expected==[c for row in p['plaintext'] for c in row] and len(expected)==1036
        assert list(map(len,p['rows']))==lengths and sorted(p['C'])==list(range(83))
        for field,obj in [('input_sha256',p['rows']),('plaintext_sha256',p['plaintext']),('key_sha256',[p['C'],p['F']]),('reading_sha256',p['pairs'])]:assert p[field]==sha(dump(obj))
        plain=[]
        for row in p['rows']:
            previous=None;out=[]
            for c in row:
                available=p['C'] if previous is None else [a for a in p['C'] if a!=previous]
                out.append(p['F'][available.index(c)]);previous=c
            plain.append(out)
        assert plain==p['plaintext']
        q={c:j for j,c in enumerate(p['C'])};pairs=[v for c in range(83) for v in (p['F'][q[c]],p['F'][q[c]-1])];assert pairs==p['pairs']
        assert f['status']=='HEURISTIC_CANDIDATE' and len(f['starts'])==4 and len(f['sweeps'])==16
        training=[row[:2*len(row)//3] for row in p['rows']];assert sum(map(len,training))==688
        for restart,initial in enumerate(f['starts']):
            assert initial['seed']==300900+10000*li+100*i+restart and initial['key_sha256']==sha(dump(initial['key']))
            rng=np.random.default_rng(initial['seed']);assert rng.choice(m['size'],size=166,p=m['unigrams']).tolist()==initial['key']
            key=list(initial['key']);_,prior=validate(training,key,m,probs,scoregram)
            for iteration in range(4):
                rec=f['sweeps'][4*restart+iteration];assert rec['restart']==restart and rec['iteration']==iteration and rec['seed']==300900+10000*li+100*i+1000+10*restart+iteration
                assert sorted(rec['order'])==list(range(83)) and rec['counts']==[m['size']**2]*83
                assert all(b>=a-1e-7 for a,b in zip([prior]+rec['curve'],rec['curve']))
                for c,pair in zip(rec['order'],rec['chosen']):
                    assert len(pair)==2 and all(0<=v<m['size'] for v in pair)
                    key[2*c:2*c+2]=pair;updates+=1
                assert key==rec['key'] and rec['key_sha256']==sha(dump(key))
                _,score=validate(training,key,m,probs,scoregram)
                assert abs(score-rec['score'])<1e-6 and abs(rec['curve'][-1]-score)<1e-6
                prior=score;endkeys+=1;trials+=sum(rec['counts'])
        selected=max(range(16),key=lambda j:f['sweeps'][j]['score']);assert selected==f['selected']
        assert f['key']==f['sweeps'][selected]['key'] and f['key_sha256']==f['sweeps'][selected]['key_sha256']
        validate(p['rows'],f['key'],m,probs,scoregram,f['decoded'])
        assert f['texts']==[''.join(m['alphabet'][v] for v in row) for row in f['decoded']]
        oracle=f['oracle_diagnostic'];validate(p['rows'],pairs,m,probs,scoregram,oracle['decoded'])
        def correct(decoded):return sum(sum(a==b for a,b in zip(row[2*len(row)//3:],truth[2*len(truth)//3:])) for row,truth in zip(decoded,p['plaintext']))
        assert f['suffix_correct']==correct(f['decoded']) and oracle['suffix_correct']==correct(oracle['decoded']) and f['suffix_total']==oracle['suffix_total']==348
        _,true_score=validate(training,pairs,m,probs,scoregram)
        summary.append(dict(lang=lang,index=i,suffix_correct=f['suffix_correct'],oracle_correct=oracle['suffix_correct'],selected_score=f['sweeps'][selected]['score'],true_pair_score=true_score,seconds=f['seconds']))
    admitted=all(f['suffix_correct']>=.9*348 for f in r['fits'][lang]);assert r['actual_fits'][lang]==dict(admitted=admitted) and not admitted
    sourcegrams[lang]=len(cache)
assert endkeys==64 and updates==5312 and trials==7885664
receipt=dict(result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),helpers_sha256=sha((P/'audit_helpers.py').read_bytes()),end_keys_audited=endkeys,update_trace_semantics=updates,production_candidate_calls=trials,toy_candidate_optima_checked=toytrials,source_quadgrams=sourcegrams,cases=summary,scope='Allendkey backwardoptimum-Scalarscores; forwardtie replay shared; productiontrial optima not all independentlyrescored')
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
