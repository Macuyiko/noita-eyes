import itertools,json,time
from core import HERE,ROOT,sha,digest,advance,scan
def small():
    total=0
    for d,s in itertools.product(range(5),repeat=2):
      destinations={}
      for h in range(5):
        deck=list(range(5));j=(h+d)%5;deck[h],deck[j]=deck[j],deck[h];deck=deck[-s:]+deck[:-s]if s else deck
        destinations[h]=[deck.index(q)for q in range(5)]
      for first in [set(range(5))]+[{h}for h in range(5)]:
       for later in itertools.product([{0,1},{0},{1}],repeat=3):
        for observed in itertools.product([False,True],repeat=4):
            paths=[(q,())for q in range(5)];states=set(range(5))
            for H,emit in zip([first]+list(later),observed):
                paths=[(destinations[h][q],word+(h,))for q,word in paths for h in H if(q==h)==emit]
                states=advance(states,H,emit,5,d,s);assert states=={q for q,word in paths}
            total+=1
    assert total==64800;return total
def source_positions(src):
    n,d,s,k=src['parameter'];out=[]
    for row,word in zip(src['rows'],src['words']):
        deck=src['key'][:];trace=[[deck.index(c)for c in range(n)]]
        for t,(c,h)in enumerate(zip(row,word)):
            assert deck[h]==c and h<(n if t==0 else k);j=(h+d)%n;deck[h],deck[j]=deck[j],deck[h];deck=deck[-s:]+deck[:-s]if s else deck
            trace.append([deck.index(c)for c in range(n)])
        out.append(trace)
    return out
def main():
    assert not(HERE/'result.json').exists();start=time.perf_counter();raw=json.loads((ROOT/'data/corpus.json').read_bytes());rows=[raw['full'][n]for n in raw['names']];assert sum(map(len,rows))==1036
    smallcount=small();priorpath=ROOT/'experiments/naugam_known_transport/result.json';prior=json.loads(priorpath.read_bytes())
    n904path=ROOT/'experiments/naugam_content_prefix/result.json';n904=json.loads(n904path.read_bytes());records=[]
    for item in prior['records']:
        if item['status']!='UNRESOLVED':continue
        profile=n904['canonical_profiles'][item['profile']]
        known=[{t:h for t,h in enumerate(profile['A3_heads'if i<3 else'B6_heads'],1)}for i in range(9)]
        free,Tfree=scan(rows,item['parameter'],[{}for _ in rows]);conditioned,T=scan(rows,item['parameter'],known)
        assert all(a<=b for token,trace in T.items()for a,b in zip(trace,Tfree[token]))
        records.append(dict(profile=item['profile'],alias=item['alias'],known_heads=[sorted(v.items())for v in known],word_free=free,word_conditioned=conditioned))
        assert time.perf_counter()-start<90
    srcpath=ROOT/'experiments/naugam_content_full/source.json';src=json.loads(srcpath.read_bytes());positions=source_positions(src)
    known=[{t:word[t]for t in range(1,13 if i<3 else 5)}for i,word in enumerate(src['words'])]
    # Source B6crib is four body cells, unlike the candidate B6five-cell words.
    source_free,_=scan(src['rows'],src['parameter'],[{}for _ in rows],positions)
    source_crib,_=scan(src['rows'],src['parameter'],known,positions)
    assert source_free['status']==source_crib['status']=='PROJECTED_VIABLE'
    negative,_=scan(rows,src['parameter'],known)
    failure=next(v for v in negative['failed_panel_card_pairs']if v[:2]==[0,62]);assert failure[2]==13
    assert time.perf_counter()-start<90
    result=dict(status='COMPLETE',records=records,controls=dict(small_specs=smallcount,source_no_words=source_free,source_with_words=source_crib,N905_negative=negative),
                seconds=time.perf_counter()-start,coordinates='zero-based/header-inclusive/half-open',all_target_exposed=True,no_full_key_or_plaintext_claim=True,
                hashes={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'data/corpus.json',priorpath,n904path,srcpath,HERE/'PLAN.md',HERE/'core.py',HERE/'run.py']})
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(status='COMPLETE',small_specs=smallcount,seconds=result['seconds'],outcomes=[dict(profile=v['profile'],K=v['alias']['K'],free=v['word_free']['status'],conditioned=v['word_conditioned']['status'],conditioned_certificate=v['word_conditioned']['certificate']['order']if v['word_conditioned']['certificate']else None)for v in records]),indent=2))
if __name__=='__main__':main()
