"""Independent direct-set audit; does not import runner."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
raw=(P/'result.json').read_bytes(); result=json.loads(raw)
corpus=(ROOT/'data/corpus.json').read_bytes();rows=json.loads(corpus)['full']
assert sha(corpus)==result['corpus_sha256']
assert sha((P/'run.py').read_bytes())==result['code_sha256']
assert sha((P/'PLAN.md').read_bytes())==result['plan_sha256']
assert sum(map(len,rows.values()))==1036

def rank(row,t):
    prior=[j for j in range(1,t) if row[j]==row[t]]
    return len(set(row[prior[-1]+1:t])) if prior else None

for control in result['controls']:
    key=control['rank_characters'];order=control['initial_order']; model=control['model']
    assert len(key)==83 and sorted(order)==list(range(83))
    assert len(set(key))==37
    assert sha(dump([key,order]))==control['key_sha256']
    assert sha(dump(control['plaintext']))==control['plaintext_sha256']
    for n,row in control['rows'].items():
        assert len(row)==len(rows[n]);deck=order[:]
        for t,ch in enumerate(control['plaintext'][n],1):
            available=deck if model=='mtf' else [v for v in order if v!=row[t-1]]
            assert key[available.index(row[t])]==ch
            if model=='mtf':deck.remove(row[t]);deck.insert(0,row[t])
            r=rank(row,t)
            if model=='mtf' and r is not None:assert key[r]==ch
    # Direct pairwise equivalences and per-label cap on full known plaintext.
    groups={};pairs={}
    for n,row in control['rows'].items():
        for t,ch in enumerate(control['plaintext'][n],1):
            r=rank(row,t)
            if model=='mtf' and r is None:continue
            k=r if model=='mtf' else row[t]
            groups.setdefault(k,set()).add(ch)
            if model=='omission' and t>=2:pairs.setdefault((row[t-1],row[t]),set()).add(ch)
    assert max(map(len,groups.values()))<=(1 if model=='mtf' else 2)
    assert all(len(s)==1 for s in pairs.values())

for test in result['tests']:
    crib=test['crib'];assert sha(dump(crib))==test['crib_sha256']
    for model,check in test['checks'].items():
        if check['status']=='CONTRADICTION':
            for witness in check['conflicts']:
                chars=set()
                for ch,(n,t) in witness['readings'].items():
                    assert crib[n][t-1]==ch;chars.add(ch)
                    if witness['kind']=='rank':assert rank(rows[n],t)==witness['key']
                    elif witness['kind']=='label':assert rows[n][t]==witness['key']
                    else:assert rows[n][t-1:t+1]==witness['key']
                assert len(chars)>(2 if witness['kind']=='label' else 1)
        elif check['status']=='CONSISTENT_PARTIAL_RANK_MAP':
            mapping={int(k):v for k,v in check['mapping'].items()};seen={}
            for n,row in rows.items():
                expected={}
                for t in range(1,len(row)):
                    r=rank(row,t)
                    if r is None:continue
                    if t<=len(crib[n]):
                        ch=crib[n][t-1];assert mapping[r]==ch
                        seen.setdefault(r,set()).add(ch)
                    elif r in mapping:expected[str(t)]=mapping[r]
                assert expected==check['forecasts'][n]
            assert {r:next(iter(s)) for r,s in seen.items()}==mapping
            assert sum(map(len,check['forecasts'].values()))==check['forecast_count']
        else:raise AssertionError('Unexpected unchecked status')
receipt=dict(result_sha256=sha(raw),checker_sha256=sha(Path(__file__).read_bytes()),
             verified='Corpus/code/plan/crib/key hashes; full physical control transcripts; independent direct-set ranks, contradiction witnesses and all 58 conditional assignments. No plaintext accuracy test.')
(P/'check_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
print(json.dumps(receipt))
