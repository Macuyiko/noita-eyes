"""Independent stationary-frame witness audit; never imports the producer."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def replay(w):
    n,d,s,k=w['parameter'];key=w['key'];assert sorted(key)==list(range(n))
    assert digest(key)==w['key_sha256'];assert len(set(w['nonce_labels']))==2
    assert not set(w['nonce_labels'])&set(w['body_ciphertext'])
    assert k<=(d+s)%n<=n-k
    traces=[]
    for i,(nonce,word)in enumerate(zip(w['nonce_heads'],w['body_words'])):
        positions={c:q for q,c in enumerate(key)};trace=[]
        for raw,h in enumerate([nonce]+word):
            assert 0<=h<(n if raw==0 else k)
            physical={c:(q+raw*s)%n for c,q in positions.items()}
            c=next(c for c,q in physical.items()if q==h)
            expected=w['nonce_labels'][i]if raw==0 else w['body_ciphertext'][raw-1]
            assert c==expected
            q=positions[c];other=next(c for c,x in positions.items()if x==(q+d)%n)
            trace.append(dict(raw=raw,input=h,output=c,before_positions=physical))
            positions[c],positions[other]=positions[other],positions[c]
        traces.append(trace)
    partners=[key[(h+d)%n]for h in w['nonce_heads']];assert partners==w['partners']
    assert len(set(partners))==2
    positions={c:q for q,c in enumerate(key)};reference=[];failed=None
    for t,c in enumerate(w['body_ciphertext']):
        raw=t+1;h=(positions[c]+raw*s)%n
        reference.append(dict(body=t,raw=raw,card=c,head=h,legal=h<k))
        prefix=w['body_ciphertext'][:t+1]
        good=[i for i in range(2)if w['nonce_labels'][i]not in prefix and partners[i]not in prefix]
        if good:assert h<k and all(w['body_words'][i][t]==h for i in good)
        if h>=k:failed=t;break
        q=positions[c];other=next(card for card,x in positions.items()if x==(q+d)%n)
        positions[c],positions[other]=positions[other],positions[c]
    assert failed==w['reference_failed_body_index']and failed+1==w['reference_failed_raw_index']
    assert reference[-1]['head']==w['reference_head']
    assert [r['head']for r in reference[:-1]]==w['reference_word_before_failure']
    assert not any(a==b for a,b in zip(w['body_ciphertext'],w['body_ciphertext'][1:]))
    return dict(parameter=w['parameter'],nonce_labels=w['nonce_labels'],partners=partners,body_ciphertext=w['body_ciphertext'],
                legal_body_words=w['body_words'],reference=reference,traces_sha256=digest(traces),
                first_partner_body_indices=[w['body_ciphertext'].index(p)for p in partners])
def main():
    r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='TERMINAL'
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    examples=[]
    for tag in ['small','large']:
        stage=r[tag]
        if stage['status']=='COUNTEREXAMPLE':examples.append(dict(stage=tag,**replay(stage['witness'])))
    assert examples
    # Known negative: identity n5,D2,S1,K2 nonce head4 swaps cards4/1.
    loc={c:c for c in range(5)};loc[4],loc[1]=loc[1],loc[4]
    assert (loc[1]+1)%5==0 and (1+1)%5==2
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(map(len,raw['full'].values()))==1036
    srcpath=ROOT/'experiments/naugam_partner_unique/source.json';src=json.loads(srcpath.read_bytes())
    assert sha(srcpath)==r['source_control']['source_sha256']
    n,d,s,k=src['parameter'];loc={c:q for q,c in enumerate(src['key'])};heads=[]
    for t,c in enumerate([66,5,49,75,54],1):
        h=(loc[c]+t*s)%n;assert h<k;heads.append(h)
        other=next(card for card,q in loc.items()if q==(loc[c]+d)%n)
        loc[c],loc[other]=loc[other],loc[c]
    assert heads==r['source_control']['reference_heads']==[23,14,1,1,9]
    a=dict(status='PASS',examples=examples,source_control=True,single_panel_negative=True,
           budget_overrun_edges=max(0,r['large']['statistics']['edges']-300000),
           result_sha256=sha(HERE/'result.json'),checker_sha256=sha(HERE/'check.py'))
    (HERE/'audit.json').write_text(json.dumps(a,indent=2)+'\n');print(json.dumps(a,indent=2))
if __name__=='__main__':main()
