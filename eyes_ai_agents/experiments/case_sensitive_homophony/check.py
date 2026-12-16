import collections,hashlib,json,math,sys,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent;sys.path.insert(0,str(P))
from model import build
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
    assert row[:4]==other[:4] and row[-4:]==other[-4:]
    for a,b in ((1,cut),(cut,len(row))):
        assert collections.Counter(row[a:b])==collections.Counter(other[a:b]) and grams(row[a:b],2)==grams(other[a:b],2)
        assert row[a:a+4]==other[a:a+4] and row[b-4:b]==other[b-4:b]
def repeated(data):
    c=collections.Counter()
    for row in data.values():c.update(grams(row[1:],4))
    return {g:n for g,n in c.items() if n>1}
assert repeated(rows)==repeated(control)
def score(segments,m):
    s=m['size'];counts=collections.Counter(v for row in segments for v in row);N=sum(counts.values());g=collections.Counter()
    for row in segments:g.update(grams(row,4))
    markov=math.fsum(n*float(m['quad_scores'][((a*s+b)*s+c)*s+d]) for (a,b,c,d),n in g.items())
    prior=-math.fsum(n*math.log(n/(N*float(m['unigrams'][v]))) for v,n in counts.items())
    return dict(total=markov+prior,markov=markov,monogram_prior=prior,chars=N,windows=sum(g.values()),per_character=(markov+prior)/N)
def audit_fit(fit,rawrows,m):
    assert fit['status']=='HEURISTIC_CANDIDATE' and len(fit['restarts'])==8
    key=fit['mapping'];assert sha(dump(key))==fit['key_sha256']
    plain={n:[key[v] for v in row[1:]] for n,row in rawrows.items()};assert plain==fit['decoded']
    assert {n:''.join(m['alphabet'][v] for v in row) for n,row in plain.items()}==fit['text']
    train=[];suffix=[]
    for n,row in plain.items():
        cut=2*len(rawrows[n])//3-1;train.append(row[:cut]);suffix.append(row[cut:])
    assert sum(map(len,train))==679 and sum(map(len,suffix))==348
    for field,segs in [('train_score',train),('suffix_score',suffix)]:
        for k,v in score(segs,m).items():assert abs(v-fit[field][k])<1e-6
    assert max(restart['score'] for restart in fit['restarts'])==fit['train_score']['total']
fits=0
for c in r['combinations']:
    m=build(c['language'])
    for k,v in c['model'].items():assert m[k]==v
    text=(ROOT/'experiments/homophonic_language/resources'/f"{c['language']}.txt").read_text(encoding='utf-8-sig');lines=text.splitlines()
    start=next(i for i,l in enumerate(lines) if l.startswith('*** START OF '));end=next(i for i,l in enumerate(lines) if l.startswith('*** END OF '));normalized=[];gap=False
    for ch in unicodedata.normalize('NFC','\n'.join(lines[start+1:end])):
        if ch in m['alphabet'][:-1]:
            if gap and normalized:normalized.append(' ')
            normalized.append(ch);gap=False
        else:gap=True
    assert sha(''.join(normalized).encode())==m['normalized_sha256']
    for p,f in zip(c['plants'],c['fits']):
        assert sha(dump(p['mapping']))==p['key_sha256'] and sha(dump(p['rows']))==p['input_sha256'] and sha(dump(p['plaintext']))==p['plaintext_sha256']
        for n,row in p['rows'].items():
            assert len(row)==len(rows[n]) and all(a!=b for a,b in zip(row[1:],row[2:]))
            assert [p['mapping'][v] for v in row[1:]]==p['plaintext'][n]
        source=m['values'][8*len(m['values'])//10:][p['offset']:p['offset']+1027].tolist();assert source==[v for row in p['plaintext'].values() for v in row]
        audit_fit(f,p['rows'],m);fits+=1;right=0
        for n,truth in p['plaintext'].items():
            cut=2*len(p['rows'][n])//3-1;right+=sum(a==b for a,b in zip(f['decoded'][n][cut:],truth[cut:]))
        assert right/348==f['suffix_accuracy']
    assert c['admitted']==all(f['suffix_accuracy']>=.9 for f in c['fits'])
    if c['admitted']:
        for name,data in [('actual',rows),('control',control)]:audit_fit(c[name],data,m);fits+=1
    else:assert 'actual' not in c and 'control' not in c
assert fits==8
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),fits=fits,
             verified='Independent case-preserving normalization, scalarCounter selected scores/text/accuracy, allplantmaps/source slices, control body-split hists/bigrams/endpoints/repeated4grams and input-key hashes. Model tables shared; nonselectedrestart maps not stored/audited.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
