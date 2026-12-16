import collections,hashlib,itertools,json,math,sys
from pathlib import Path

P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(ROOT))
from experiments.case_sensitive_homophony.model import build
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_text(encoding='utf-8'));assert r['terminal']
cb=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(cb)['full']
assert sha(cb)==r['corpus_sha256'] and sum(map(len,rows.values()))==1036
for name,digest in r['dependencies'].items():assert sha((ROOT/name).read_bytes())==digest
ctrlbytes=(ROOT/'experiments/omission_actual/inputs.json').read_bytes();assert sha(ctrlbytes)==r['control_sha256']
control=dict(zip(rows,next(c['full'] for c in json.loads(ctrlbytes)['cases'] if c['name']=='control')))

def grams(row,k):return collections.Counter(tuple(row[i:i+k]) for i in range(len(row)-k+1))
for name,row in rows.items():
    other=control[name];cut=2*len(row)//3
    for a,b in ((0,cut),(1,cut),(cut,len(row))):
        assert collections.Counter(row[a:b])==collections.Counter(other[a:b])
        assert grams(row[a:b],2)==grams(other[a:b],2)
        assert row[a:a+4]==other[a:a+4] and row[b-4:b]==other[b-4:b]
def repeated(data):
    counts=collections.Counter()
    for row in data.values():counts.update(grams(row,4))
    return {g:n for g,n in counts.items() if n>1}
assert repeated(rows)==repeated(control)

def positional(codes,initial=None):
    initial=list(range(83)) if initial is None else list(initial)
    positions=[0]*len(initial)
    for i,card in enumerate(initial):positions[card]=i
    out=[]
    for rank in codes:
        card=positions.index(rank);out.append(card)
        positions=[rank-p if p<=rank else p for p in positions]
        assert positions[card]==0
    return out
def transformed(data,h):return {n:positional(row[h:]) for n,row in data.items()}

tiny=0
for C in itertools.permutations(range(3)):
    for G in itertools.product(range(2),repeat=3):
        H=[G[c] for c in C]
        for codes in itertools.product(range(3),repeat=4):
            physical=[G[c] for c in positional(codes,C)]
            assert physical==[H[c] for c in positional(codes,list(range(3)))];tiny+=1
assert tiny==r['tiny_absorption_cases_before_target']==3888

def score(segments,m):
    s=m['size'];counts=collections.Counter(v for row in segments for v in row);N=sum(counts.values());g=collections.Counter()
    for row in segments:g.update(grams(row,4))
    markov=math.fsum(n*float(m['quad_scores'][((a*s+b)*s+c)*s+d]) for (a,b,c,d),n in g.items())
    prior=-math.fsum(n*math.log(n/(N*float(m['unigrams'][v]))) for v,n in counts.items())
    return dict(total=markov+prior,markov=markov,monogram_prior=prior,chars=N,
                windows=sum(g.values()),per_character=(markov+prior)/N)

def audit_fit(fit,data,h,m):
    assert fit['status']=='HEURISTIC_CANDIDATE' and len(fit['restarts'])==8
    key=fit['mapping'];assert sha(dump(key))==fit['key_sha256']
    derived=transformed(data,h);plain={n:[key[v] for v in row] for n,row in derived.items()}
    assert plain==fit['decoded']
    assert {n:''.join(m['alphabet'][v] for v in row) for n,row in plain.items()}==fit['text']
    train=[];suffix=[]
    for n,row in plain.items():
        cut=2*len(data[n])//3-h;train.append(row[:cut]);suffix.append(row[cut:])
    assert sum(map(len,train))==688-9*h and sum(map(len,suffix))==348
    for field,seq in [('train_score',train),('suffix_score',suffix)]:
        for k,v in score(seq,m).items():assert abs(v-fit[field][k])<1e-6
    assert max(v['score'] for v in fit['restarts'])==fit['train_score']['total']
    if 'derived_sha256' in fit:assert sha(dump(derived))==fit['derived_sha256']

fits=0;accuracies=[]
for lang in ('en','fi'):
    m=build(lang)
    for combo in [c for c in r['combinations'] if c['language']==lang]:
        h=combo['h']
        for k,v in combo['model'].items():assert m[k]==v
        for plant,fit in zip(combo['plants'],combo['fits']):
            assert sha(dump([plant['C'],plant['G']]))==plant['key_sha256']
            assert sha(dump(plant['rows']))==plant['input_sha256']
            assert sha(dump(plant['plaintext']))==plant['plaintext_sha256']
            assert sorted(plant['C'])==list(range(83))
            assert plant['H']==[plant['G'][card] for card in plant['C']]
            derived=transformed(plant['rows'],h)
            assert {n:[plant['H'][v] for v in row] for n,row in derived.items()}==plant['plaintext']
            for n,row in plant['rows'].items():
                assert len(row)==len(rows[n])
                physical=positional(row[h:],plant['C'])
                assert [plant['G'][card] for card in physical]==plant['plaintext'][n]
            reserve=m['values'][8*len(m['values'])//10:]
            assert reserve[plant['offset']:plant['offset']+1036-9*h].tolist()==[v for row in plant['plaintext'].values() for v in row]
            audit_fit(fit,plant['rows'],h,m);fits+=1;right=0
            for n,truth in plant['plaintext'].items():
                cut=2*len(plant['rows'][n])//3-h
                right+=sum(a==b for a,b in zip(fit['decoded'][n][cut:],truth[cut:]))
            assert right/348==fit['suffix_accuracy'];accuracies.append(right/348)
        assert combo['admitted']==all(f['status']=='HEURISTIC_CANDIDATE' and f['suffix_accuracy']>=.9 for f in combo['fits'])
        if combo['admitted']:
            for name,data in [('actual',rows),('control',control)]:audit_fit(combo[name],data,h,m);fits+=1
        else:assert 'actual' not in combo and 'control' not in combo
receipt=dict(status='PASS',result_sha256=sha((P/'result.json').read_bytes()),
             checker_sha256=sha(Path(__file__).read_bytes()),fits=fits,absorption_fixtures=tiny,
             minimum_plant_suffix_accuracy=min(accuracies),maximum_plant_suffix_accuracy=max(accuracies),
             limits='Model builder shared; nonselected restart maps and individual proposals not independently audited.')
(P/'check.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
