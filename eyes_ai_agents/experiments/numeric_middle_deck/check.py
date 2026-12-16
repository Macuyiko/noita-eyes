"""Independent position updates and scalar scoring; shared model-table builder."""
import collections,hashlib,json,math,re,sys,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sys.path.insert(0,str(P))
from run import model
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
raw=(P/'result.json').read_bytes();r=json.loads(raw);assert r['terminal']
corpus=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(corpus)['full']
assert sha(corpus)==r['corpus_sha256']
for path,digest in r['dependencies'].items():assert sha((ROOT/path).read_bytes())==digest
controlraw=(ROOT/'experiments/omission_actual/inputs.json').read_bytes();assert sha(controlraw)==r['control_input_sha256']
ctrl=next(c for c in json.loads(controlraw)['cases'] if c['name']=='control');control=dict(zip(rows,ctrl['full']))

def grams(rows,k):return collections.Counter(tuple(row[i:i+k]) for row in rows.values() for i in range(len(row)-k+1))
for n,row in rows.items():
    other=control[n];cut=2*len(row)//3
    assert len(row)==len(other)
    for a,b in ((0,cut),(cut,len(row))):
        assert collections.Counter(row[a:b])==collections.Counter(other[a:b])
        assert grams({n:row[a:b]},2)==grams({n:other[a:b]},2)
        assert row[a:a+4]==other[a:a+4] and row[b-4:b]==other[b-4:b]
assert {g:c for g,c in grams(rows,4).items() if c>1}=={g:c for g,c in grams(control,4).items() if c>1}

def decode(data,h):
    out={}
    for n,row in data.items():
        positions=list(range(83));ranks=[]
        for card in row[h:]:
            old=positions[card];ranks.append(old)
            for c,p in enumerate(positions):
                if c==card:continue
                if old<41 and old<p<=41:positions[c]-=1
                elif old>41 and 41<=p<old:positions[c]+=1
            positions[card]=41
            assert sorted(positions)==list(range(83))
        out[n]=ranks
    return out

def score(sequences,m):
    counts=collections.Counter(v for row in sequences for v in row);N=sum(counts.values());markov=0.;s=m['size']
    for row in sequences:
        for i in range(len(row)-3):
            a,b,c,d=row[i:i+4];markov+=float(m['quad_scores'][((a*s+b)*s+c)*s+d])
    prior=-sum(n*math.log(n/(N*float(m['unigrams'][c]))) for c,n in counts.items())
    return dict(total=markov+prior,markov=markov,monogram_prior=prior,chars=N,windows=sum(max(0,len(row)-3) for row in sequences),per_character=(markov+prior)/N)

def audit_fit(f,selectors,h,m):
    if f['status']!='HEURISTIC_CANDIDATE':return
    key=f['mapping'];assert len(key)==83 and sha(dump(key))==f['key_sha256']
    assert len(f['restarts'])==8 and max(a['score'] for a in f['restarts'])==f['train_score']['total']
    decoded={n:[key[v] for v in row] for n,row in selectors.items()};assert decoded==f['decoded']
    assert {n:''.join(m['alphabet'][v] for v in row) for n,row in decoded.items()}==f['text']
    trains=[];suffixes=[]
    for n,row in decoded.items():
        cut=2*(len(row)+h)//3-h;trains.append(row[:cut]);suffixes.append(row[cut:])
    for field,sequences in [('train_score',trains),('suffix_score',suffixes)]:
        direct=score(sequences,m)
        for k,v in direct.items():assert abs(v-f[field][k])<1e-6

for c in r['combinations']:
    h=c['h'];m=model(c['language']);assert m['alphabet']==c['alphabet']
    for k,v in c['model'].items():assert m[k]==v
    # Independent whitespace state machine checks the normalization stream.
    text=(ROOT/'experiments/homophonic_language/resources'/f"{c['language']}.txt").read_text(encoding='utf-8-sig')
    lines=text.splitlines();start=next(i for i,l in enumerate(lines) if l.startswith('*** START OF '));end=next(i for i,l in enumerate(lines) if l.startswith('*** END OF '))
    normalized=[];space=False
    for ch in unicodedata.normalize('NFC','\n'.join(lines[start+1:end])).lower():
        if ch in m['alphabet'][:-1]:
            if space and normalized:normalized.append(' ')
            normalized.append(ch);space=False
        else:space=True
    assert sha(''.join(normalized).encode())==m['normalized_sha256']
    for p in c['plants']:
        assert sha(dump(p['mapping']))==p['key_sha256'] and sha(dump(p['plaintext']))==p['input_sha256']
        selectors=decode(p['raw'],h);assert selectors==p['selectors']
        assert {n:[p['mapping'][v] for v in row] for n,row in selectors.items()}==p['plaintext']
        assert all(len(p['raw'][n])==len(rows[n]) for n in rows)
        audit_fit(p['fit'],selectors,h,m)
        right=total=0
        for n,row in p['plaintext'].items():
            cut=2*(len(row)+h)//3-h;right+=sum(a==b for a,b in zip(p['fit']['decoded'][n][cut:],row[cut:]));total+=len(row)-cut
        assert p['suffix_accuracy']==right/total
    assert c['admitted']==all(p['suffix_accuracy']>=.9 for p in c['plants'])
    if not c['admitted']:assert 'actual' not in c and 'control' not in c
    else:
        for name,data in [('actual',rows),('control',control)]:
            derived=decode(data,h);assert sha(dump(derived))==c[name]['derived_sha256'];audit_fit(c[name],derived,h,m)
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),
             verified='Independent normalization, position decoding, all supplied-map plant replay, all frozen texts/accuracy/selected scalar scores, control invariants and hashes. Model table builder shared; nonselected restart maps not stored or audited.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
