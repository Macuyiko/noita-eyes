import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def predicted(card,oldraw,raw,word,n,d,s):
    h=word[oldraw-1];deck=[None]*n;deck[h]=card;other=iter(c for c in range(n)if c!=card)
    for q in range(n):
        if deck[q]is None:deck[q]=next(other)
    for t in range(oldraw,raw):
        h=word[t-1];j=(h+d)%n;deck[h],deck[j]=deck[j],deck[h];deck=deck[-s:]+deck[:-s]if s else deck
    return deck.index(card)
def encrypt(word,key,param):
    n,d,s,k=param;deck=key[:];row=[]
    for t,h in enumerate(word):
        assert 0<=h<(n if t==0 else k);row.append(deck[h]);j=(h+d)%n;deck[h],deck[j]=deck[j],deck[h];deck=deck[-s:]+deck[:-s]if s else deck
    return row
def main():
    r=json.loads((HERE/'result.json').read_bytes());assert r['status']=='COMPLETE'
    for name,h in r['hashes'].items():assert sha(ROOT/name)==h,name
    raw=json.loads((ROOT/'data/corpus.json').read_bytes());assert sum(map(len,raw['full'].values()))==1036
    parent=ROOT/'experiments/naugam_content_prefix';old=json.loads((parent/'result.json').read_bytes());config=json.loads((parent/'config.json').read_bytes())
    expected=[(v['profile'],alias['layout'])for v in old['accepted']['actual']for alias in old['canonical_profiles'][v['profile']]['aliases']]
    assert [(v['profile'],v['alias']['layout'])for v in r['records']]==expected
    certificates=[];survivors=[];newcells=0
    for v in r['records']:
        w=next(w for w in old['accepted']['actual']if w['profile']==v['profile']);p=old['canonical_profiles'][v['profile']]
        assert v['prefix_key']==w['key']and v['nonce_heads']==w['nonce_heads']and digest(v['prefix_key'])==v['key_sha256']
        n,d,s,k=v['parameter'];assert(n,d,s,k)==(83,w['D'],w['S'],v['alias']['K'])
        failed=False
        for i,panel in enumerate(v['panels']):
            row=raw['full'][raw['names'][i]];assert panel['panel']==raw['names'][i]
            known=p['A3_heads'if i<3 else'B6_heads'];word=panel['body_heads'];assert word[:len(known)]==known
            # Verify ALL repeated-card constraints inside known and forced words
            # by starting a separate physical test deck at its last observation.
            for t in range(1,len(word)+1):
                c=row[t];earlier=[u for u in range(1,t)if row[u]==c]
                if earlier:assert predicted(c,earlier[-1],t,word,n,d,s)==word[t-1]
            for add in panel['additional']:
                t=add['raw'];earlier=max(u for u in range(1,t)if row[u]==row[t]);h=predicted(row[t],earlier,t,word,n,d,s)
                assert add['card']==row[t]and add['head']==h and add['conditional_character']==config['alphabets'][v['alias']['layout']][h];newcells+=1
            failure=panel['rejection']
            if failure:
                assert failure['reason']=='read_window';t=failure['raw'];c=row[t];earlier=max(u for u in range(1,t)if row[u]==c)
                h=predicted(c,earlier,t,word,n,d,s);assert h==failure['head']and h>=k and failure['card']==c
                certificates.append(dict(profile=v['profile'],layout=v['alias']['layout'],panel=panel['panel'],old_raw=earlier,next_raw=t,forced_head=h,K=k));failed=True
            else:
                stop=panel['stop'];assert stop and stop['reason']=='unseen_ciphertext_card'
                t=stop['raw'];assert row[t]not in row[1:t]and t==len(word)+1
                out=encrypt([v['nonce_heads'][i]]+word,v['prefix_key'],v['parameter']);assert out==row[:len(out)]
        assert(v['status']=='REJECTED')==failed
        if not failed:survivors.append((v['profile'],v['alias']['layout']))
    src=json.loads((ROOT/'experiments/naugam_content_full/source.json').read_bytes())
    assert [encrypt(word,src['key'],src['parameter'])for word in src['words']]==src['rows']
    assert r['controls']['complete_five_card_one_step_cases']==75000
    assert len(survivors)==r['surviving_aliases']==4
    assert sorted({p for p,l in survivors})==r['surviving_profiles']==[7,8,11]
    record=dict(status='PASS',rejection_certificates=certificates,surviving_aliases=survivors,conditional_extra_cells=newcells,
                full1036_source_independently_replayed=True,all_surviving_extended_prefix_keys_replayed=True,
                result_sha256=sha(HERE/'result.json'),checker_sha256=sha(HERE/'check.py'))
    (HERE/'audit.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record,indent=2))
if __name__=='__main__':main()
