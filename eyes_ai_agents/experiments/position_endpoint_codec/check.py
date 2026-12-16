import collections,hashlib,itertools,json,math,sys
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.case_sensitive_homophony.model import build
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
raw=(P/'result.json').read_bytes();r=json.loads(raw);assert r['terminal']
cb=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(cb)['full'];assert sha(cb)==r['corpus_sha256'] and sum(map(len,rows.values()))==1036
for p,digest in r['dependencies'].items():assert sha((ROOT/p).read_bytes())==digest
ctrlbytes=(ROOT/'experiments/omission_actual/inputs.json').read_bytes();assert sha(ctrlbytes)==r['control_sha256']
control=dict(zip(rows,next(c['full'] for c in json.loads(ctrlbytes)['cases'] if c['name']=='control')))
def grams(row,k):return collections.Counter(tuple(row[i:i+k]) for i in range(len(row)-k+1))
for n,row in rows.items():
    other=control[n];cut=2*len(row)//3
    for a,b in ((0,cut),(1,cut),(cut,len(row))):
        assert collections.Counter(row[a:b])==collections.Counter(other[a:b]) and grams(row[a:b],2)==grams(other[a:b],2)
        assert row[a:a+4]==other[a:a+4] and row[b-4:b]==other[b-4:b]
def repeated(data):
    c=collections.Counter()
    for row in data.values():c.update(grams(row,4))
    return {g:n for g,n in c.items() if n>1}
assert repeated(rows)==repeated(control)
def positional(row,side,n=83):
    positions=list(range(n));out=[]
    for rank in row:
        card=positions.index(rank);out.append(card)
        for c,p in enumerate(positions):
            if c==card:continue
            if side=='front' and p<rank:positions[c]+=1
            elif side=='back' and p>rank:positions[c]-=1
        positions[card]=0 if side=='front' else n-1
    return out
# Post-target independent finite proof fixtures, no model/selection change.
tiny=0
for C in itertools.permutations(range(3)):
    for G in itertools.product(range(2),repeat=3):
        H=[G[c] for c in C]
        for codes in itertools.product(range(3),repeat=4):
            for side in ('front','back'):
                deck=list(C);expected=[]
                for rank in codes:
                    card=deck.pop(rank);expected.append(G[card]);deck.insert(0 if side=='front' else len(deck),card)
                assert [H[v] for v in positional(codes,side,3)]==expected;tiny+=1
assert tiny==7776
def transformed(data,h,side):return {n:positional(row[h:],side) for n,row in data.items()}
def score(segments,m):
    s=m['size'];counts=collections.Counter(v for row in segments for v in row);N=sum(counts.values());g=collections.Counter()
    for row in segments:g.update(grams(row,4))
    markov=math.fsum(n*float(m['quad_scores'][((a*s+b)*s+c)*s+d]) for (a,b,c,d),n in g.items());prior=-math.fsum(n*math.log(n/(N*float(m['unigrams'][v]))) for v,n in counts.items())
    return dict(total=markov+prior,markov=markov,monogram_prior=prior,chars=N,windows=sum(g.values()),per_character=(markov+prior)/N)
def audit_fit(fit,data,h,side,m):
    assert fit['status']=='HEURISTIC_CANDIDATE' and len(fit['restarts'])==8
    key=fit['mapping'];assert sha(dump(key))==fit['key_sha256'];derived=transformed(data,h,side)
    plain={n:[key[v] for v in row] for n,row in derived.items()};assert plain==fit['decoded']
    assert {n:''.join(m['alphabet'][v] for v in row) for n,row in plain.items()}==fit['text']
    train=[];suffix=[]
    for n,row in plain.items():cut=2*len(data[n])//3-h;train.append(row[:cut]);suffix.append(row[cut:])
    assert sum(map(len,train))==688-9*h and sum(map(len,suffix))==348
    for field,seq in [('train_score',train),('suffix_score',suffix)]:
        for k,v in score(seq,m).items():assert abs(v-fit[field][k])<1e-6
    assert max(v['score'] for v in fit['restarts'])==fit['train_score']['total']
    if 'derived_sha256' in fit:assert sha(dump(derived))==fit['derived_sha256']
fits=0
for lang in ('en','fi'):
    m=build(lang)
    for c in [x for x in r['combinations'] if x['language']==lang]:
        h,side=c['h'],c['side']
        for k,v in c['model'].items():assert m[k]==v
        for p,f in zip(c['plants'],c['fits']):
            assert sha(dump([p['C'],p['G']]))==p['key_sha256'] and sha(dump(p['rows']))==p['input_sha256'] and sha(dump(p['plaintext']))==p['plaintext_sha256']
            assert sorted(p['C'])==list(range(83)) and p['H']==[p['G'][card] for card in p['C']]
            numeric=transformed(p['rows'],h,side)
            assert {n:[p['H'][v] for v in row] for n,row in numeric.items()}==p['plaintext']
            for n,row in p['rows'].items():
                assert len(row)==len(rows[n]);deck=p['C'][:];plain=[]
                for rank in row[h:]:
                    card=deck.pop(rank);plain.append(p['G'][card]);deck.insert(0 if side=='front' else len(deck),card)
                assert plain==p['plaintext'][n]
            source=m['values'][8*len(m['values'])//10:][p['offset']:p['offset']+1036-9*h].tolist();assert source==[v for row in p['plaintext'].values() for v in row]
            audit_fit(f,p['rows'],h,side,m);fits+=1;right=0
            for n,truth in p['plaintext'].items():cut=2*len(p['rows'][n])//3-h;right+=sum(a==b for a,b in zip(f['decoded'][n][cut:],truth[cut:]))
            assert right/348==f['suffix_accuracy']
        assert c['admitted']==all(f['status']=='HEURISTIC_CANDIDATE' and f['suffix_accuracy']>=.9 for f in c['fits'])
        if c['admitted']:
            for name,data in [('actual',rows),('control',control)]:audit_fit(c[name],data,h,side,m);fits+=1
        else:assert 'actual' not in c and 'control' not in c
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),fits=fits,tiny_order_absorption_cases=tiny,
             verified='Independent position-array transform/trueC-Gphysicalplant replay/numericH equivalence, allselectedscores-text-accuracy-inputkeyhashes/rawcontrolinvariants. Tiny prooffixtures added aftertarget exposure; modelbuilder shared; nonselectedrestart maps notstored/audited.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
