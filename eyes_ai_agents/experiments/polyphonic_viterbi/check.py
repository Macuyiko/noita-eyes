"""Backward DP optimum and independent Counter language/physical-plant audit.

Reference tie-policy replay and model table builder are shared, explicitly.
Backward optimum, selected-path scalar scores and source counts are separate.
"""
import collections,hashlib,itertools,json,math,re,sys,unicodedata
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from reference import decode as tied_decode
from experiments.numeric_middle_deck.run import model
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_bytes())
assert r['terminal'] and r['corpus_sha256']==sha((ROOT/'data/corpus.json').read_bytes())
corpus=json.loads((ROOT/'data/corpus.json').read_bytes())['full'];lengths=list(map(len,corpus.values()))
assert sum(lengths)==1036
for name,digest in r['dependencies'].items():assert sha((ROOT/name).read_bytes())==digest,name

def backwards(row,key,quad,s):
    if len(row)<4:return 0.
    future=[0.]*8
    for t in range(len(row)-4,-1,-1):
        now=[]
        for state in range(8):
            a,b,c=[key[2*row[t+j]+((state>>(2-j))&1)] for j in range(3)]
            prefix=(a*s+b)*s+c
            now.append(max(float(quad[prefix*s+key[2*row[t+3]+bit]])+future[((state&3)<<1)|bit] for bit in (0,1)))
        future=now
    return max(future)

def counts_model(lang,m):
    source=(ROOT/'experiments/homophonic_language/resources'/f'{lang}.txt').read_bytes();assert sha(source)==m['source_sha256']
    txt=source.decode('utf-8-sig');start=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',txt,re.M);end=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',txt,re.M)
    alphabet=m['alphabet'];text=unicodedata.normalize('NFC',txt[start.end():end.start()]).lower()
    text=' '.join(''.join(c if c in alphabet[:-1] else ' ' for c in text).split())
    assert sha(text.encode())==m['normalized_sha256']
    values=[alphabet.index(c) for c in text];assert values==m['values'].tolist()
    train=values[:7*len(values)//10];s=len(alphabet)
    counts={k:collections.Counter(tuple(train[t:t+k]) for t in range(len(train)-k+1)) for k in range(1,5)}
    contexts={k:collections.Counter(tuple(train[t:t+k-1]) for t in range(len(train)-k+1)) for k in (2,3,4)}
    unigrams=[(counts[1][(i,)]+.5)/(len(train)+.5*s) for i in range(s)]
    assert np.allclose(unigrams,m['unigrams'],rtol=0,atol=1e-15)
    cache={}
    def scoregram(g):
        if g not in cache:
            value=unigrams[g[-1]]
            for k in (2,3,4):
                suffix=g[-k:];value=(counts[k][suffix]+20*value)/(contexts[k][suffix[:-1]]+20)
            cache[g]=math.log(value)
            a,b,c,d=g
            assert abs(cache[g]-float(m['quad_scores'][((a*s+b)*s+c)*s+d]))<1e-12
        return cache[g]
    return values,unigrams,scoregram,cache

def validate_decode(rows,key,m,probs,scoregram,claimed=None):
    decoded=tied_decode(rows,key,m['quad_scores'],m['size'],m['unigrams'])
    if claimed is not None:assert decoded['decoded']==claimed
    markov=0.;counter=collections.Counter()
    for raw,out in zip(rows,decoded['decoded']):
        assert len(raw)==len(out) and all(ch in key[2*c:2*c+2] for c,ch in zip(raw,out))
        grams=collections.Counter(tuple(out[t:t+4]) for t in range(len(out)-3))
        scalar=sum(n*scoregram(g) for g,n in grams.items())
        optimum=backwards(raw,key,m['quad_scores'],m['size'])
        assert abs(scalar-optimum)<1e-7
        markov+=scalar;counter.update(out)
    n=sum(counter.values());prior=-sum(c*math.log(c/(n*probs[ch])) for ch,c in counter.items())
    assert abs(markov-decoded['markov'])<1e-7 and abs(prior-decoded['prior'])<1e-7
    return decoded,markov+prior

summary=[];audited=0;uniquegrams={}
for lang in ('en','fi'):
    m=model(lang)
    assert all(m[k]==r['sources'][lang][k] for k in r['sources'][lang])
    values,probs,scoregram,cache=counts_model(lang,m)
    assert len(r['plants'][lang])==len(r['fits'][lang])==2
    for i,(p,f) in enumerate(zip(r['plants'][lang],r['fits'][lang])):
        assert p['seed']==299001+1000*(lang=='fi')+i
        assert list(map(len,p['rows']))==lengths and len(p['C'])==len(p['F'])==83 and sorted(p['C'])==list(range(83))
        assert p['key_sha256']==sha(dump([p['C'],p['F']])) and p['input_sha256']==sha(dump(p['rows'])) and p['plaintext_sha256']==sha(dump(p['plaintext']))
        expected=values[9*len(values)//10+p['offset']:9*len(values)//10+p['offset']+1036]
        assert p['offset']==9000+3000*i and expected==[ch for row in p['plaintext'] for ch in row]
        actual=[]
        for row in p['rows']:
            previous=None;out=[]
            for c in row:
                available=p['C'] if previous is None else [a for a in p['C'] if a!=previous]
                out.append(p['F'][available.index(c)]);previous=c
            actual.append(out)
        assert actual==p['plaintext']
        q={c:j for j,c in enumerate(p['C'])}
        pairs=[v for c in range(83) for v in (p['F'][q[c]],p['F'][q[c]-1])]
        assert pairs==p['pairs'] and p['reading_sha256']==sha(dump(pairs))
        training=[row[:2*len(row)//3] for row in p['rows']]
        assert sum(map(len,training))==688 and f['status']=='HEURISTIC_CANDIDATE' and len(f['restarts'])==8
        scores=[]
        for j,restart in enumerate(f['restarts']):
            key=restart['key'];assert len(key)==166 and all(0<=c<m['size'] for c in key)
            assert restart['key_sha256']==sha(dump(key)) and restart['seed']==299900+10000*(lang=='fi')+100*i+j and restart['proposals']==25000
            _,score=validate_decode(training,key,m,probs,scoregram)
            assert abs(score-restart['score'])<1e-6;scores.append(score);audited+=1
        selected=max(range(8),key=lambda j:f['restarts'][j]['score']);assert selected==f['selected']
        assert f['key']==f['restarts'][selected]['key'] and f['key_sha256']==f['restarts'][selected]['key_sha256']
        full,_=validate_decode(p['rows'],f['key'],m,probs,scoregram,f['decoded'])
        assert f['texts']==[''.join(m['alphabet'][c] for c in row) for row in f['decoded']]
        oracle=f['oracle_diagnostic'];validate_decode(p['rows'],pairs,m,probs,scoregram,oracle['decoded'])
        def accuracy(decoded):return sum(sum(a==b for a,b in zip(row[2*len(row)//3:],truth[2*len(truth)//3:])) for row,truth in zip(decoded,p['plaintext']))
        assert accuracy(f['decoded'])==f['suffix_correct'] and accuracy(oracle['decoded'])==oracle['suffix_correct'] and f['suffix_total']==oracle['suffix_total']==348
        # Diagnostic only, after frozen selection: where does the true pair key score?
        _,true_score=validate_decode(training,pairs,m,probs,scoregram)
        summary.append(dict(lang=lang,index=i,suffix_correct=f['suffix_correct'],oracle_correct=oracle['suffix_correct'],selected_train_score=f['restarts'][selected]['score'],true_pair_train_score=true_score))
    admitted=all(f['suffix_correct']>=.9*348 for f in r['fits'][lang])
    assert r['actual_fits'][lang]==dict(admitted=admitted) and not admitted
    uniquegrams[lang]=len(cache)
# Regenerate preflight fixtures and independent exhaustive maxima.
rng=np.random.default_rng(299100);fixtures=[]
for n in range(3,9):
    for case in range(2):
        row=rng.integers(0,83,size=n).tolist();key=rng.integers(0,3,size=166,dtype=np.int64);quad=rng.uniform(-6,-.01,size=81);probs=np.array([.2,.3,.5])
        got=tied_decode([row],key,quad,3,probs);opt=backwards(row,key,quad,3)
        brute=max(sum(float(quad[((a*3+b)*3+c)*3+d]) for a,b,c,d in zip(out,out[1:],out[2:],out[3:])) for out in ([int(key[2*c+bit]) for c,bit in zip(row,bits)] for bits in itertools.product((0,1),repeat=n)))
        assert abs(opt-brute)<1e-10 and abs(got['markov']-brute)<1e-10
        record=r['fixtures'][len(fixtures)]
        assert record['length']==n and record['case']==case and record['paths']==2**n and abs(record['score']-got['total'])<1e-9
        fixtures.append(record)
receipt=dict(result_sha256=sha((P/'result.json').read_bytes()),checker_sha256=sha(Path(__file__).read_bytes()),best_restart_keys_audited=audited,fixture_paths=sum(x['paths'] for x in fixtures),source_quadgrams_verified=uniquegrams,cases=summary,scope='Backward optimum and Counter scoring independent; forward tie-policy replay and model builder shared')
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
