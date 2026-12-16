import hashlib,itertools,json,time
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def move(q,h,n,d,s):
    j=(h+d)%n
    return ((j if q==h else h if q==j else q)+s)%n
def transport(row,heads,param,start=1):
    n,d,s,k=param;positions={};word=[];added=[];trace=[];rejected=None;stop=None
    for raw in range(start,len(row)):
        c=row[raw];given=raw-start<len(heads)
        if given:h=heads[raw-start]
        elif c in positions:h=positions[c]
        else:stop=dict(raw=raw,reason='unseen_ciphertext_card',card=c);break
        if not 0<=h<k:rejected=dict(raw=raw,reason='read_window',card=c,head=h,K=k);break
        if c in positions and positions[c]!=h:rejected=dict(raw=raw,reason='tracked_card_position',card=c,head=h,forced=positions[c]);break
        occupant=next((a for a,q in positions.items()if q==h),None)
        if occupant is not None and occupant!=c:rejected=dict(raw=raw,reason='wrong_tracked_card_at_readhead',card=c,occupant=occupant,head=h);break
        positions[c]=h;trace.append(dict(raw=raw,card=c,head=h,given=given));word.append(h)
        if not given:added.append(dict(raw=raw,card=c,head=h))
        positions={a:move(q,h,n,d,s)for a,q in positions.items()}
    return dict(status='REJECTED'if rejected else'UNRESOLVED_FRONTIER'if stop else'FULL_ROW_COMPATIBLE_TRANSPORT',
                rejection=rejected,stop=stop,additional=added,body_heads=word,trace=trace)
def controls():
    count=0
    for deck in itertools.permutations(range(5)):
      for h,c,d,s in itertools.product(range(5),repeat=4):
        board=list(deck);j=(h+d)%5;board[h],board[j]=board[j],board[h];board=board[-s:]+board[:-s]if s else board
        assert move(deck.index(c),h,5,d,s)==board.index(c);count+=1
    assert count==75000
    source=json.loads((ROOT/'experiments/naugam_content_full/source.json').read_bytes())
    for row,word in zip(source['rows'],source['words']):
        result=transport(row,word[1:],source['parameter']);assert result['status']=='FULL_ROW_COMPATIBLE_TRANSPORT'and result['body_heads']==word[1:]
    return dict(complete_five_card_one_step_cases=count,full1036_source_transport=True)
def main():
    assert not(HERE/'result.json').exists();started=time.perf_counter();raw=json.loads((ROOT/'data/corpus.json').read_bytes())
    assert sum(map(len,raw['full'].values()))==1036
    parent=ROOT/'experiments/naugam_content_prefix';r=json.loads((parent/'result.json').read_bytes());config=json.loads((parent/'config.json').read_bytes())
    calibration=controls();records=[]
    for w in r['accepted']['actual']:
      p=r['canonical_profiles'][w['profile']]
      for alias in p['aliases']:
        param=[83,w['D'],w['S'],alias['K']];panels=[]
        for i,name in enumerate(raw['names']):
            headword=p['A3_heads'if i<3 else'B6_heads'];out=transport(raw['full'][name],headword,param)
            for extra in out['additional']:extra['conditional_character']=config['alphabets'][alias['layout']][extra['head']]
            panels.append(dict(panel=name,**out))
        records.append(dict(profile=w['profile'],alias=alias,parameter=param,status='REJECTED'if any(v['status']=='REJECTED'for v in panels)else'UNRESOLVED',
                            panels=panels,prefix_key=w['key'],nonce_heads=w['nonce_heads'],key_sha256=digest(w['key'])))
    n905=next(v for v in records if v['profile']==5);assert n905['status']=='REJECTED'and n905['panels'][0]['rejection']['head']==51
    result=dict(status='COMPLETE',controls=calibration,records=records,alias_count=len(records),surviving_aliases=sum(v['status']=='UNRESOLVED'for v in records),
                surviving_profiles=sorted({v['profile']for v in records if v['status']=='UNRESOLVED'}),seconds=time.perf_counter()-started,
                coordinates='zero-based/header-inclusive/half-open',all_target_data_exposed=True,full_key_or_plaintext_established=False,
                hashes={str(p.relative_to(ROOT)):sha(p)for p in [ROOT/'data/corpus.json',parent/'result.json',parent/'config.json',ROOT/'experiments/naugam_content_full/source.json',ROOT/'experiments/naugam_content_full/obstruction.json',HERE/'PLAN.md',HERE/'run.py']})
    assert result['seconds']<30
    (HERE/'result.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items()if k not in ['records','hashes']},indent=2))
    for v in records:print(json.dumps(dict(profile=v['profile'],layout=v['alias']['layout'],D=v['parameter'][1],S=v['parameter'][2],K=v['parameter'][3],status=v['status'],first=v['panels'][0]['rejection']or v['panels'][0]['additional'])))
if __name__=='__main__':main()
