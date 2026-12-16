import hashlib,json,random
from pathlib import Path

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
ALPHABETS={'ascii32':''.join(chr(i) for i in range(32,115)),
           'base83':'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz#$%*+,-.:;=?@[]^_{|}~'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def config(mode,keyed,h):
    alpha=ALPHABETS[mode];password=[alpha.index(ch)+1 for ch in 'LUMIKKI']
    keyword=[alpha.index(ch) for ch in 'LUMIKKI'] if keyed else []
    deck=list(dict.fromkeys(keyword+list(range(83))))
    return {'mode':mode,'keyword':keyed,'h':h,'password':password,'initial_deck':deck,
            'key_sha256':digest({'password':password,'initial_deck':deck})}

def process(values,key,decrypt):
    deck=key['initial_deck'][:];out=[]
    for t,value in enumerate(values):
        shift=key['password'][t%7]+deck[0]+1
        i=deck.index(value);j=(i+(-shift if decrypt else shift))%83
        out.append(deck[j]);deck[i],deck[j]=deck[j],deck[i]
    return out

def main():
    path=ROOT/'data/corpus.json';corpus=json.loads(path.read_text(encoding='utf-8'));rows=corpus['full']
    assert sum(map(len,rows.values()))==1036
    keys=[config(mode,keyed,h) for mode in ALPHABETS for keyed in (False,True) for h in (0,1)]
    fixtures=[];phrase='THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG. LUMIKKI 0123456789 '
    for index,key in enumerate(keys):
        alpha=ALPHABETS[key['mode']];plain={};raw={};rng=random.Random(328001+index)
        for p,(name,row) in enumerate(rows.items()):
            text=''.join(phrase[(11*p+t)%len(phrase)] for t in range(len(row)-key['h']))
            if key['mode']=='base83':text=text.replace(' ','_')
            values=[alpha.index(ch) for ch in text];encrypted=process(values,key,False)
            assert process(encrypted,key,True)==values
            plain[name]=text;raw[name]=([rng.randrange(83)] if key['h'] else [])+encrypted
        fixtures.append({'key':key,'plaintext':plain,'raw':raw,'plaintext_sha256':digest(plain),'input_sha256':digest(raw)})
    actual=[]
    for key in keys:
        alpha=ALPHABETS[key['mode']]
        values={name:process(row[key['h']:],key,True) for name,row in rows.items()}
        actual.append({'key':key,'decoded_values':values,'texts':{name:''.join(alpha[v] for v in row) for name,row in values.items()}})
    deps=[path,HERE/'PLAN.md',Path(__file__),ROOT/'experiments/transpose_circle/source/hutton.js',
          ROOT/'experiments/lumikki_crc/RESULTS.md',ROOT/'experiments/hutton_front_feedback/result.json']
    report={'hashes':{str(p.relative_to(ROOT)):sha(p) for p in deps},'alphabets':ALPHABETS,'fixtures':fixtures,'actual':actual,
            'coordinates':'raw zero-based header-inclusive half-open; h1body b=raw-1; all1036loaded; h1explicit1027'}
    (HERE/'result.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
    for a in actual:
        print(a['key']['mode'],'keyword',a['key']['keyword'],'h',a['key']['h'])
        for name,text in a['texts'].items():print(name+': '+text)

if __name__=='__main__':main()
