"""Frozen creative cribs: necessary checks, never plaintext recovery."""
import hashlib,json,random,string
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()

def cribs(extended=False):
    return {n:('thanks for playing noita' if n in ('E1','W1','E2') else
               'this ' if n in ('W2','W3') else 'this is an' if n=='E3' else
               'this is a ciphertext' if extended else 'this is a ')
            for n in ('E1','W1','E2','W2','E3','W3','E4','W4','E5')}

def ranks(row):
    recent=[]; out={}
    for t,c in enumerate(row[1:],1):
        if c in recent:
            out[t]=recent.index(c); recent.remove(c)
        recent.insert(0,c)
    return out

def check(rows,crib,model):
    groups={}; pairs={}; conflicts=[]
    for n,row in rows.items():
        known=ranks(row)
        for t,ch in enumerate(crib[n],1):
            if model=='mtf' and t not in known:continue
            key=known[t] if model=='mtf' else row[t]
            readings=groups.setdefault(key,{})
            readings.setdefault(ch,[n,t])
            cap=1 if model=='mtf' else 2
            if len(readings)>cap:
                conflicts.append(dict(kind='rank' if model=='mtf' else 'label',key=key,readings=dict(readings)))
                return dict(status='CONTRADICTION',conflicts=conflicts)
            if model=='omission' and t>=2:
                pair=(row[t-1],row[t]); old=pairs.setdefault(pair,(ch,[n,t]))
                if old[0]!=ch:
                    return dict(status='CONTRADICTION',conflicts=[dict(kind='pair',key=list(pair),readings={old[0]:old[1],ch:[n,t]})])
    if model=='omission':return dict(status='UNKNOWN_NECESSARY_ONLY')
    mapping={k:next(iter(v)) for k,v in groups.items()}
    forecasts={n:{str(t):mapping[r] for t,r in ranks(row).items() if t>len(crib[n]) and r in mapping} for n,row in rows.items()}
    return dict(status='CONSISTENT_PARTIAL_RANK_MAP',mapping=mapping,forecasts=forecasts,
                forecast_count=sum(map(len,forecasts.values())))

def fixture(rows,model):
    rng=random.Random(27801 if model=='mtf' else 27802)
    alphabet=string.ascii_lowercase+string.digits+' '
    key=list((alphabet*3)[:83]);rng.shuffle(key)
    order=list(range(83));rng.shuffle(order)
    plaintext={};encoded={}
    for n,row in rows.items():
        prefix=cribs(True)[n]
        text=prefix+''.join(rng.choice(alphabet) for _ in range(len(row)-1-len(prefix)))
        plaintext[n]=text; deck=order[:]; out=[rng.randrange(83)]
        for ch in text:
            available=deck if model=='mtf' else [v for v in order if v!=out[-1]]
            rank=rng.choice([i for i in range(len(available)) if key[i]==ch])
            c=available[rank];out.append(c)
            if model=='mtf':deck.remove(c);deck.insert(0,c)
        encoded[n]=out
    assert check(encoded,plaintext,model)['status']!='CONTRADICTION'
    return dict(model=model,rank_characters=key,initial_order=order,plaintext=plaintext,rows=encoded,
                key_sha256=sha(dump([key,order])),plaintext_sha256=sha(dump(plaintext)))

def main():
    raw=(ROOT/'data/corpus.json').read_bytes()
    assert sha(raw)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276'
    rows=json.loads(raw)['full'];assert sum(map(len,rows.values()))==1036
    # Recovery fixtures precede actual evaluation.
    controls=[fixture(rows,m) for m in ('mtf','omission')]
    tests=[]
    for extended in (False,True):
        crib=cribs(extended)
        tests.append(dict(name='extension' if extended else 'base',crib=crib,crib_sha256=sha(dump(crib)),
                          checks={m:check(rows,crib,m) for m in ('mtf','omission')}))
    result=dict(corpus_sha256=sha(raw),code_sha256=sha(Path(__file__).read_bytes()),
                plan_sha256=sha((P/'PLAN.md').read_bytes()),coordinates='zero-based header-inclusive; crib starts at raw 1',
                controls=controls,tests=tests,exposure='All target exposed. Phrases selected after prefix lengths; no independent validation or recovered key.')
    (P/'result.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps([{**{'name':t['name']},'checks':t['checks']} for t in tests],indent=2))

if __name__=='__main__':main()
