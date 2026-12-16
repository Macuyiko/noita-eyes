import collections,hashlib,json,math,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[2];sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT/'experiments/homophonic_language'))
from experiments.numeric_middle_deck.run import model
from experiments.polyphonic_pair_blocks.audit_helpers import source_counts
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_bytes());assert r['terminal']
for name,path in [('corpus_sha256',ROOT/'data/corpus.json'),('parent_sha256',P.parent/'result.json'),('prior_sha256',ROOT/'experiments/omission_block_moves/result.json')]:assert r[name]==sha(path.read_bytes())
for name,h in r['dependencies'].items():assert sha((ROOT/name).read_bytes())==h
prior=json.loads((ROOT/'experiments/omission_block_moves/result.json').read_bytes());parent=json.loads((P.parent/'result.json').read_bytes());actual=list(parent['decoded'].values());assert sum(map(len,actual))==1036
def scalar(rows,key,probs,gram):
    decoded=[[key[c] for c in row] for row in rows];counts=collections.Counter(c for row in decoded for c in row)
    grams=collections.Counter(tuple(row[t:t+4]) for row in decoded for t in range(len(row)-3))
    markov=sum(n*gram(g) for g,n in grams.items());n=sum(counts.values())
    return markov-sum(k*math.log(k/(n*probs[c])) for c,k in counts.items()),decoded
def audit(rows,f,m,probs,gram):
    assert f['status']=='HEURISTIC_CANDIDATE' and len(f['restarts'])==8
    training=[row[:2*len(row)//3] for row in rows]
    for rec in f['restarts']:
        key=rec['key'];assert len(key)==len(set(key))==26 and all(0<=c<m['size'] for c in key) and rec['key_sha256']==sha(dump(key)) and rec['proposals']==250000
        score,_=scalar(training,key,probs,gram);assert abs(score-rec['score'])<1e-6
    selected=max(range(8),key=lambda j:f['restarts'][j]['score']);assert selected==f['selected'] and f['key']==f['restarts'][selected]['key'] and f['key_sha256']==f['restarts'][selected]['key_sha256']
    _,decoded=scalar(rows,f['key'],probs,gram);assert decoded==f['decoded'] and f['texts']==[''.join(m['alphabet'][c] for c in row) for row in decoded]
    return decoded
summary=[];audited=0;usedterms={}
for li,lang in enumerate(('en','fi')):
    m=model(lang);assert all(m[k]==r['models'][lang][k] for k in r['models'][lang]);_,probs,gram,cache=source_counts(lang,m,sha)
    assert r['mechanics'][lang]['proposals']==128 and r['mechanics'][lang]['swap']>0 and r['mechanics'][lang]['replacement']>0
    for i,(p,f) in enumerate(zip(r['plants'][lang],r['fits'][lang])):
        assert p['plaintext']==prior['plants'][lang][1 if lang=='en' else i]['plaintext'] and p['seed']==307001+1000*li+i
        assert len(p['key'])==len(set(p['key']))==26
        for name,obj in [('key_sha256',p['key']),('input_sha256',p['rows']),('plaintext_sha256',p['plaintext'])]:assert p[name]==sha(dump(obj))
        assert [[p['key'][c] for c in row] for row in p['rows']]==p['plaintext']
        decoded=audit(p['rows'],f,m,probs,gram);correct=sum(sum(a==b for a,b in zip(row[2*len(row)//3:],truth[2*len(truth)//3:])) for row,truth in zip(decoded,p['plaintext']))
        assert correct==f['suffix_correct'] and all(rec['seed']==307900+10000*li+100*i+j for j,rec in enumerate(f['restarts']))
        summary.append(dict(lang=lang,case=i,suffix_correct=correct));audited+=8
    assert r['actual'][lang]['admitted'] and all(f['suffix_correct']>=.9*348 for f in r['fits'][lang])
    f=r['actual'][lang]['fit'];audit(actual,f,m,probs,gram);audited+=8
    assert all(rec['seed']==308500+10000*li+j for j,rec in enumerate(f['restarts']))
    # Operation-ID reorders transport the frozen mapping, not a newfit ornull.
    for control in parent['controls']:
        q=control['permutation'];renamed=[[q[c] for c in row] for row in actual];key=[0]*26
        for old,new in enumerate(q):key[new]=f['key'][old]
        oldscore,old=scalar(actual,f['key'],probs,gram);newscore,new=scalar(renamed,key,probs,gram)
        assert old==new and abs(oldscore-newscore)<1e-9
    usedterms[lang]=len(cache)
assert audited==48
out=dict(result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),restart_keys_audited=audited,source_quadgram_terms=usedterms,calibration=summary,fixed_key_texts_per_profile=9,operation_ID_invariances_per_profile=16,scope='Scalarsource-Counterreadoutaudit/fixedwitnessonly/noactualplaintext-language-orGAKexclusion')
(P/'check.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
