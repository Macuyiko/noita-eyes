from pathlib import Path
import collections,hashlib,json,math,random,sys,unicodedata

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
sys.path.insert(0,str(ROOT))
from experiments.case_sensitive_homophony.model import build

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def transpose(row,columns):
    matrix=[row[i:i+26]+[None]*(26-len(row[i:i+26])) for i in range(0,len(row),26)]
    vertical=list(zip(*matrix))
    return [v for c in columns for v in vertical[c] if v is not None]

def score(segments,m):
    s=m['size'];counts=collections.Counter(v for row in segments for v in row);N=sum(counts.values())
    grams=collections.Counter(tuple(row[i:i+4]) for row in segments for i in range(len(row)-3))
    markov=math.fsum(n*float(m['quad_scores'][((a*s+b)*s+c)*s+d]) for (a,b,c,d),n in grams.items())
    prior=-math.fsum(n*math.log(n/(N*float(m['unigrams'][v]))) for v,n in counts.items())
    return {'total':markov+prior,'markov':markov,'monogram_prior':prior,'chars':N,'windows':sum(grams.values()),'per_character':(markov+prior)/N}

def audit_fit(fit,tokens,m):
    assert fit['status']=='HEURISTIC_CANDIDATE' and len(fit['restarts'])==8
    key=fit['mapping'];assert len(key)==83 and digest(key)==fit['key_sha256']
    decoded={name:[key[v] for v in row] for name,row in tokens.items()}
    assert decoded==fit['decoded']
    assert {name:''.join(m['alphabet'][v] for v in row) for name,row in decoded.items()}==fit['text']
    train=[row[:2*len(row)//3] for row in decoded.values()];suffix=[row[2*len(row)//3:] for row in decoded.values()]
    assert sum(map(len,train))==688 and sum(map(len,suffix))==348
    for field,segs in [('train_score',train),('suffix_score',suffix)]:
        for k,v in score(segs,m).items():assert abs(v-fit[field][k])<1e-6
    assert abs(max(x['score'] for x in fit['restarts'])-fit['train_score']['total'])<1e-6

def normalized(lang,m):
    text=(ROOT/'experiments/homophonic_language/resources'/f'{lang}.txt').read_text(encoding='utf-8-sig')
    lines=text.splitlines();start=next(i for i,l in enumerate(lines) if l.startswith('*** START OF '));end=next(i for i,l in enumerate(lines) if l.startswith('*** END OF '))
    out=[];gap=False
    for ch in unicodedata.normalize('NFC','\n'.join(lines[start+1:end])):
        if ch in m['alphabet'][:-1]:
            if gap and out:out.append(' ')
            out.append(ch);gap=False
        else:gap=True
    body=''.join(out)
    assert hashlib.sha256(body.encode()).hexdigest()==m['normalized_sha256']
    assert body==''.join(m['alphabet'][v] for v in m['values'])

def audit_plant(p,fit,rows,m,offset):
    assert p['offset']==offset and digest(p['key'])==p['key_sha256']
    assert digest(p['raw'])==p['raw_sha256'] and digest(p['plaintext'])==p['plaintext_sha256']
    source=m['values'][8*len(m['values'])//10:][offset:offset+1036].tolist()
    assert source==[v for row in p['plaintext'].values() for v in row]
    tokens={}
    for name,row in p['raw'].items():
        assert len(row)==len(rows[name]) and all(a!=b for a,b in zip(row,row[1:]))
        tokens[name]=transpose(row,range(26))
        assert [p['key'][v] for v in tokens[name]]==p['plaintext'][name]
    audit_fit(fit,tokens,m)
    right=sum(sum(a==b for a,b in zip(truth[2*len(truth)//3:],fit['decoded'][name][2*len(truth)//3:])) for name,truth in p['plaintext'].items())
    assert right/348==fit['suffix_accuracy']

def main():
    r=json.loads((HERE/'result.json').read_text(encoding='utf-8'));assert r['terminal'] and r['gate_pass']
    assert r['calibration_generation']=='source-length-fractions-v2'
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h
    corpus=json.loads((ROOT/'data/corpus.json').read_text(encoding='utf-8'));rows=corpus['full']
    assert sum(map(len,rows.values()))==1036 and r['columns']==list(range(26))
    control=list(range(26));random.Random(326100).shuffle(control);assert control==r['control_columns']
    for n in range(1,158):
        assert sorted(transpose(list(range(n)),range(26)))==list(range(n))
    for name,row in rows.items():
        assert transpose(list(range(len(row))),range(26))==r['raw_index_maps'][name]
        assert collections.Counter(transpose(row,control))==collections.Counter(row)
        # Each vertical column is preserved intact, common control order across
        # all panels. Raw horizontal windows and split histograms are not claimed.
        for c in range(26):assert transpose(row,[c])==row[c::26]
    fits=0
    for e in r['profiles']:
        lang=e['language'];m=build(lang);normalized(lang,m)
        for k,v in e['model'].items():assert m[k]==v
        reserved=len(m['values'])-8*len(m['values'])//10
        for i,(p,f) in enumerate(zip(e['plants'],e['fits'],strict=True)):
            assert p['seed']==326501+10000*(lang=='fi')+i
            audit_plant(p,f,rows,m,(reserved-1036)*(i+1)//3);assert f['suffix_accuracy']>=.9;fits+=1
        for label,cols in [('actual',range(26)),('control',control)]:
            tokens={name:transpose(row,cols) for name,row in rows.items()}
            assert tokens==e[label]['tokens'];audit_fit(e[label]['fit'],tokens,m);fits+=1
    initial=json.loads((HERE/'result.offset_initial.json').read_text(encoding='utf-8'))
    assert not initial['terminal'] and len(initial['profiles'])==1 and initial['profiles'][0]['language']=='en'
    assert not any(k in initial['profiles'][0] for k in ('actual','control'))
    for name,h in initial['hashes'].items():
        path=HERE/'run.offset_initial.py' if Path(name)==Path('experiments/native_column_reading/run.py') else ROOT/name
        assert sha(path)==h
    m=build('en');e=initial['profiles'][0]
    for i,(p,f) in enumerate(zip(e['plants'],e['fits'],strict=True)):
        audit_plant(p,f,rows,m,31000+3000*i);fits+=1
    mf=build('fi');assert len(mf['values'])-8*len(mf['values'])//10==31096
    assert 31000+1036>31096 and 34000+1036>31096
    assert fits==10
    receipt={'status':'PASS','result_sha256':sha(HERE/'result.json'),'checker_sha256':sha(Path(__file__)),
             'fits_checked':fits,'amended_fits':8,'initial_english_fits':2,'route_roundtrip_lengths':157,
             'scope':'Independent matrix route/source normalization/Counter selected scores/maps/texts/accuracies; all hashes, control columns, both calibration generations. Shared LM table builder; nonselected keys/proposals unaudited.'}
    (HERE/'check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))

if __name__=='__main__':main()
