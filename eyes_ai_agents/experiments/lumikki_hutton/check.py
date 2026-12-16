import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(o):return hashlib.sha256(json.dumps(o,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def inverse_positions(values,key,decrypt):
    positions=[key['initial_deck'].index(label) for label in range(83)];out=[]
    for t,value in enumerate(values):
        front=positions.index(0)
        shift=key['password'][t%len(key['password'])]+front+1
        i=positions[value];j=(i-shift if decrypt else i+shift)%83
        other=positions.index(j);out.append(other)
        positions[value],positions[other]=j,i
    return out

def main():
    r=json.loads((HERE/'result.json').read_text(encoding='utf-8'))
    for p,h in r['hashes'].items():assert sha(ROOT/p)==h
    source=ROOT/'experiments/transpose_circle/source/hutton.js'
    assert sha(source)=='79a9ed939bf14ee072df6df5d9f75998c72943f1c3a3035d8c75468a05cd2e24'
    corpus=json.loads((ROOT/'data/corpus.json').read_text(encoding='utf-8'));rows=corpus['full']
    assert sum(map(len,rows.values()))==1036 and len(r['actual'])==len(r['fixtures'])==8
    expected=[(mode,keyed,h) for mode in ('ascii32','base83') for keyed in (False,True) for h in (0,1)]
    assert [(a['key']['mode'],a['key']['keyword'],a['key']['h']) for a in r['actual']]==expected
    assert r['alphabets']['ascii32']==''.join(map(chr,range(32,115)))
    assert r['alphabets']['base83']=='0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz#$%*+,-.:;=?@[]^_{|}~'
    total=0
    for a,p in zip(r['actual'],r['fixtures'],strict=True):
        key=a['key'];assert key==p['key'];alpha=r['alphabets'][key['mode']]
        assert len(alpha)==len(set(alpha))==83 and key['password']==[alpha.index(c)+1 for c in 'LUMIKKI']
        deck=[]
        if key['keyword']:
            for c in 'LUMIKKI':
                v=alpha.index(c)
                if v not in deck:deck.append(v)
        for v in range(83):
            if v not in deck:deck.append(v)
        assert deck==key['initial_deck']
        assert key['key_sha256']==digest({'password':key['password'],'initial_deck':deck})
        assert p['input_sha256']==digest(p['raw']) and p['plaintext_sha256']==digest(p['plaintext'])
        h=key['h']
        for name,row in rows.items():
            assert len(p['raw'][name])==len(row) and len(p['plaintext'][name])==len(row)-h
            plain=[alpha.index(c) for c in p['plaintext'][name]]
            assert inverse_positions(plain,key,False)==p['raw'][name][h:]
            assert inverse_positions(p['raw'][name][h:],key,True)==plain
            actual=inverse_positions(row[h:],key,True)
            assert actual==a['decoded_values'][name]
            assert ''.join(alpha[v] for v in actual)==a['texts'][name]
            assert inverse_positions(actual,key,False)==row[h:]
            total+=len(actual)
    assert total==8252
    receipt={'status':'PASS','result_sha256':sha(HERE/'result.json'),'checker_sha256':sha(Path(__file__)),
             'literal_cases':8,'actual_decoded_cells':total,'known_key_fixtures':8,
             'scope':'Independent inverse-position forward/backward replay; all supplied-key and actual steps, fixed key conventions, alphabets and dependency hashes. Roundtrip is not historical-key evidence.'}
    (HERE/'check.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8');print(json.dumps(receipt))

if __name__=='__main__':main()
