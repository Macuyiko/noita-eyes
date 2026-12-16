"""Independent distinct-since-repeat ranks and all-offset conflict certificates."""
import copy,gzip,hashlib,itertools,json,random,unicodedata
from pathlib import Path
P=Path(__file__).resolve().parent;ROOT=P.parents[1];ALPHA=set('abcdefghijklmnopqrstuvwxyzäöå')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def known_ranks(row):
    previous={};out=[]
    for i,c in enumerate(row):out.append(len(set(row[previous[c]+1:i])) if c in previous else None);previous[c]=i
    return out
def constraints(codes,h,end):
    first={};pairs=[]
    for i,c in enumerate(codes):
        if h+i>=end:break
        if c is None:continue
        if c in first:pairs.append([c,first[c],h+i])
        else:first[c]=h+i
    return pairs
def forecast(source,start,codes,h,cut):
    mapping={r:source[start+i] for i,r in enumerate(codes) if r is not None and h+i<cut};counts={'correct':0,'wrong':0,'unknown':0}
    for i,r in enumerate(codes):
        if h+i<cut:continue
        if r is None or r not in mapping:counts['unknown']+=1
        else:counts['correct' if mapping[r]==source[start+i] else 'wrong']+=1
    return {**counts,'frozen_prefix_map':{str(k):v for k,v in sorted(mapping.items())}}
def conflict(source,start,pairs,h):
    for i,(r,a,b) in enumerate(pairs):
        if source[start+a-h]!=source[start+b-h]:return i+1
    return 0
def verify_case(c,row,source,vector):
    h=c['h'];n=len(row);ranks=known_ranks(row[h:]);assert c['ranks']==ranks and c['source_length']==len(source) and c['window_length']==n-h and c['candidate_starts']==max(0,len(source)-(n-h)+1)==len(vector)
    pre=constraints(ranks,h,2*n//3);full=constraints(ranks,h,n);assert c['prefix_pairs']==pre and c['full_pairs']==full and hashlib.sha256(vector).hexdigest()==c['vector_sha256'];survivors=[]
    for start,value in enumerate(vector):
        # Each negative points to an actual first contradiction, not a search cap.
        assert value==conflict(source,start,pre,h)
        if not value:survivors.append({'start':start,'full_conflict_index':conflict(source,start,full,h),'forecast':forecast(source,start,ranks,h,2*n//3)})
    assert survivors==c['prefix_survivors'] and len(vector)-len(survivors)==c['prefix_conflicts'] and c['full_survivors']==sum(s['full_conflict_index']==0 for s in survivors)
    return len(vector),len(survivors)
def physical_from_codes(initial,codes):
    n=len(initial);pos=[initial.index(c) for c in range(n)];raw=[]
    for code in codes:
        c=pos.index(code);raw.append(c);pos=[p+1 if p<code else p for p in pos];pos[c]=0
    return raw
def main():
    r=json.loads((P/'report.json').read_text());receipt=json.loads((P/'source_receipt.json').read_text());assert r['status']=='COMPLETE_SOURCE_WINDOW_NECESSARY_RANK_TEST' and r['producer_sha256']==sha(P/'run.py') and r['protocol_sha256']==receipt['protocol_sha256']==sha(P/'PROTOCOL.md') and r['amendment_sha256']==receipt['pre_acquisition_amendment_sha256']==sha(P/'PRE_ACQUISITION_AMENDMENT.md') and r['source_receipt_sha256']==sha(P/'source_receipt.json') and r['raw_source_sha256']==receipt['sha256']==sha(P/'raw_collection.txt') and receipt['status']==200 and receipt['bytes']==len((P/'raw_collection.txt').read_bytes())==539923
    text=(P/'raw_collection.txt').read_text(encoding='utf-8-sig');lines=text.splitlines();first=next(i for i,line in enumerate(lines) if line.startswith('*** START OF '));last=next(i for i,line in enumerate(lines) if line.startswith('*** END OF '));assert first<last and 'K. E. Holm, Helsinki, 1876.' in text;body=unicodedata.normalize('NFC','\n'.join(lines[first+1:last])).lower();texts={}
    for mode in ('fi_letters','fi_space'):
        result=[]
        for c in body:
            if c in ALPHA:result.append(c)
            elif mode=='fi_space' and result and result[-1]!=' ':result.append(' ')
        source=''.join(result).strip();assert source==(P/(mode+'.normalized.txt')).read_text(encoding='utf8') and len(source)==r['normalizations'][mode]['characters'] and hashlib.sha256(source.encode()).hexdigest()==r['normalizations'][mode]['sha256'];texts[mode]=source
    corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];assert sum(map(len,corpus.values()))==r['actual_cells_loaded']==1036 and sha(ROOT/'data/corpus.json')==r['corpus_sha256'];pf=json.loads((P/'preflight.json').read_text());assert sha(P/'preflight.json')==r['preflight_sha256'];physical=events=0
    for n in range(2,6):
        for initial in itertools.permutations(range(n)):
            for raw in itertools.product(range(n),repeat=4):
                known=known_ranks(raw)
                for front in (True,False):
                    pos=[initial.index(c) for c in range(n)]
                    for i,c in enumerate(raw):
                        rank=pos[c]
                        if known[i] is not None:assert rank==(known[i] if front else n-1-known[i]);events+=1
                        if front:pos=[p+1 if p<rank else p for p in pos];pos[c]=0
                        else:pos=[p-1 if p>rank else p for p in pos];pos[c]=n-1
                physical+=1
    assert physical==pf['physical_fixtures']==81662 and events==pf['repeat_events'];tinykeys=0
    for case in pf['tiny']:
        raw=case['raw'];source=case['text'];known=known_ranks(raw);survives=conflict(source,0,constraints(known,0,8),0)==0;feasible=0
        for initial in itertools.permutations(range(5)):
            pos=[initial.index(c) for c in range(5)];F={};valid=True;tinykeys+=1
            for c,letter in zip(raw,source):
                p=pos[c]
                if p in F and F[p]!=letter:valid=False;break
                F[p]=letter;pos=[q+1 if q<p else q for q in pos];pos[c]=0
            feasible+=valid
        assert feasible==case['full_key_count'] and survives==case['relaxation_survives'] and (not feasible or survives)
    plantcells=forecastgood=forecastunknown=0
    for i,plant in enumerate(pf['plants']):
        h=i%2;rng=random.Random(146001+i);initial=list(range(83));rng.shuffle(initial);F=[rng.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(83)];assert plant['h']==h and plant['initial']==initial and plant['rank_map']==F and plant['key_sha256']==digest([initial,F]);book='calibration';starts=[]
        for j,(name,row) in enumerate(corpus.items()):
            code=[rng.randrange(83) for _ in range(len(row)-h)];raw=physical_from_codes(initial,code);header=[rng.randrange(83)] if h else [];plain=''.join(F[p] for p in code);assert code==plant['codes'][j] and header+raw==plant['raw'][j] and plain==plant['plain'][j];starts.append(len(book));book+=plain;plantcells+=len(row)
        assert starts==plant['intended_starts'] and book==plant['source']
        for j,(name,row) in enumerate(corpus.items()):
            known=known_ranks(plant['raw'][j][h:]);assert conflict(book,starts[j],constraints(known,h,len(row)),h)==0;pred=forecast(book,starts[j],known,h,2*len(row)//3);assert pred==plant['forecasts'][j] and pred['wrong']==0;forecastgood+=pred['correct'];forecastunknown+=pred['unknown']
    with gzip.open(P/'certificate_vectors.bin.gz','rb') as f:vectors=f.read()
    assert len(vectors)==r['vector_bytes'] and sha(P/'certificate_vectors.bin.gz')==r['vectors_sha256'];assert len(r['cases'])==36;windows=surviving=0;offset=0;summary=[]
    for case in r['cases']:
        assert case['vector_offset']==offset and case['vector_length']==case['candidate_starts'];vector=vectors[offset:offset+case['vector_length']];offset+=len(vector);count,kept=verify_case(case,corpus[case['panel']],texts[case['mode']],vector);windows+=count;surviving+=kept
        summary.append({k:case[k] for k in ('mode','h','panel','candidate_starts','prefix_conflicts','full_survivors','vector_sha256')})
    assert offset==len(vectors) and windows==r['candidate_windows']==15561410 and surviving==r['prefix_surviving_windows']==794 and sum(c['full_survivors'] for c in r['cases'])==r['full_surviving_windows']==0
    for i,c in enumerate(r['controls']):
        rename=list(range(83));random.Random(146100+i).shuffle(rename);raw={name:[rename[v] for v in row] for name,row in corpus.items()};assert c['rename']==rename and c['raw_sha256']==digest(raw) and c['summary_sha256']==digest(summary) and c['all_ranks_and_survivors_identical']
        for case in r['cases']:assert known_ranks(raw[case['panel']][case['h']:])==case['ranks']
    assert len(r['controls'])==16
    # Actual artifact mutations, checked using the real full scan/certificate path.
    case=r['cases'][0];source=texts[case['mode']];row=corpus[case['panel']];vector=vectors[case['vector_offset']:case['vector_offset']+case['vector_length']];damaged=0
    for which in range(3):
        bad=copy.deepcopy(case);wrong=vector
        if which==0:next(p for p in bad['prefix_pairs'])[0]+=1
        elif which==1:bad['candidate_starts']-=1
        else:
            wrong=bytearray(vector);at=next(i for i,v in enumerate(wrong) if v);wrong[at]=0;wrong=bytes(wrong);bad['vector_sha256']=hashlib.sha256(wrong).hexdigest()
        try:verify_case(bad,row,source,wrong)
        except AssertionError:damaged+=1
    assert damaged==3
    out={'status':'PASS_ALL_SOURCE_WINDOW_RANK_CONFLICT_CERTIFICATES','candidate_windows_checked':windows,'prefix_survivors_checked':surviving,'full_survivors':0,'physical_fixtures':physical,'repeat_events':events,'tiny_initial_keys':tinykeys,'known_plant_full_cells':plantcells,'known_plant_suffix_forecasts_correct':forecastgood,'known_plant_suffix_unknown':forecastunknown,'invariant_control_streams':16,'damage_cases':damaged,'producer_sha256':sha(P/'run.py'),'checker_sha256':sha(__file__),'report_sha256':sha(P/'report.json'),'source_receipt_sha256':sha(P/'source_receipt.json'),'scope':'Exact currentGutenberg45046/two-normalizer/two-header/panel/endpoint-rank source hypothesis only; no general SnowWhite/Finnish/cipher exclusion.'}
    (P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':main()
