import gzip,hashlib,itertools,json,random,re,time,unicodedata
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;ROOT=P.parents[1];LETTERS='abcdefghijklmnopqrstuvwxyzäöå'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def normalize(body,space):
    text=unicodedata.normalize('NFC',body).lower()
    return re.sub(' +',' ',''.join(c if c in LETTERS else ' ' for c in text)).strip() if space else ''.join(c for c in text if c in LETTERS)
def ranks(row):
    seen=[];out=[]
    for c in row:
        out.append(seen.index(c) if c in seen else None)
        if c in seen:seen.remove(c)
        seen.insert(0,c)
    return out
def pairs(codes,h,cut):
    anchors={};out=[]
    for i,r in enumerate(codes):
        full=h+i
        if full>=cut:break
        if r is not None:
            if r in anchors:out.append([r,anchors[r],full])
            else:anchors[r]=full
    return out
def first_conflict(source,start,constraints,h):
    for i,(r,a,b) in enumerate(constraints):
        if source[start+a-h]!=source[start+b-h]:return i+1
    return 0
def forecast(source,start,codes,h,cut):
    F={}
    for i,r in enumerate(codes):
        if h+i<cut and r is not None:F[r]=source[start+i]
    good=wrong=unknown=0
    for i,r in enumerate(codes):
        if h+i<cut:continue
        if r is None or r not in F:unknown+=1
        elif F[r]==source[start+i]:good+=1
        else:wrong+=1
    return {'correct':good,'wrong':wrong,'unknown':unknown,'frozen_prefix_map':{str(k):v for k,v in sorted(F.items())}}
def physical(initial,rankcodes,front=True):
    deck=list(initial);raw=[]
    for p in rankcodes:
        raw.append(deck.pop(p));deck.insert(0,raw[-1]) if front else deck.append(raw[-1])
    return raw
def preflight(lengths):
    fixtures=events=0
    for n in range(2,6):
        for initial in itertools.permutations(range(n)):
            for raw in itertools.product(range(n),repeat=4):
                known=ranks(raw)
                for front in (True,False):
                    deck=list(initial)
                    for i,c in enumerate(raw):
                        p=deck.index(c)
                        if known[i] is not None:assert p==(known[i] if front else n-1-known[i]);events+=1
                        deck.pop(p);deck.insert(0,c) if front else deck.append(c)
                fixtures+=1
    rng=random.Random(146900);tiny=[]
    for i in range(32):
        if i<16:
            initial=list(range(5));rng.shuffle(initial);F=[rng.choice('abc') for _ in range(5)];code=[rng.randrange(5) for _ in range(8)];raw=physical(initial,code);text=''.join(F[p] for p in code)
        else:raw=[rng.randrange(5) for _ in range(8)];text=''.join(rng.choice('abc') for _ in raw)
        known=ranks(raw);ps=pairs(known,0,8);relax=first_conflict(text,0,ps,0)==0;feasible=0
        for initial in itertools.permutations(range(5)):
            deck=list(initial);F={};valid=True
            for c,letter in zip(raw,text):
                p=deck.index(c)
                if p in F and F[p]!=letter:valid=False;break
                F[p]=letter;deck.remove(c);deck.insert(0,c)
            feasible+=valid
        assert not feasible or relax;tiny.append({'raw':raw,'text':text,'full_key_count':feasible,'relaxation_survives':relax})
    plants=[]
    for i in range(16):
        h=i%2;rng=random.Random(146001+i);initial=list(range(83));rng.shuffle(initial);F=[rng.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(83)];raw=[];plain=[];codes=[];book='calibration';starts=[]
        for n in lengths:
            code=[rng.randrange(83) for _ in range(n-h)];body=physical(initial,code);row=([rng.randrange(83)] if h else [])+body;text=''.join(F[p] for p in code);starts.append(len(book));book+=text;raw.append(row);plain.append(text);codes.append(code)
        checks=[]
        for row,start,text in zip(raw,starts,plain):
            known=ranks(row[h:]);cut=2*len(row)//3;assert first_conflict(book,start,pairs(known,h,len(row)),h)==0
            prediction=forecast(book,start,known,h,cut);assert prediction['wrong']==0;checks.append(prediction)
        plants.append({'h':h,'seed':146001+i,'initial':initial,'rank_map':F,'raw':raw,'codes':codes,'plain':plain,'source':book,'intended_starts':starts,'forecasts':checks,'key_sha256':digest([initial,F])})
    return {'physical_fixtures':fixtures,'repeat_events':events,'tiny':tiny,'plants':plants}
def scan(raw,texts,keep_vectors):
    cases=[];vectors=[];summary=[]
    for mode,source in texts.items():
        data=np.frombuffer(source.encode('latin1'),dtype=np.uint8)
        for h in (0,1):
            for panel,row in raw.items():
                n=len(row);length=n-h;starts=max(0,len(source)-length+1);known=ranks(row[h:]);cut=2*n//3;prefix=pairs(known,h,cut);full=pairs(known,h,n);assert len(prefix)<255 and len(full)<255
                vector=np.zeros(starts,dtype=np.uint8)
                for index,(rank,a,b) in enumerate(prefix):
                    bad=(data[a-h:a-h+starts]!=data[b-h:b-h+starts])&(vector==0);vector[bad]=index+1
                survivors=[]
                for start in np.flatnonzero(vector==0).tolist():survivors.append({'start':start,'full_conflict_index':first_conflict(source,start,full,h),'forecast':forecast(source,start,known,h,cut)})
                record={'mode':mode,'h':h,'panel':panel,'window_length':length,'source_length':len(source),'candidate_starts':starts,'ranks':known,'prefix_pairs':prefix,'full_pairs':full,'prefix_survivors':survivors,'prefix_conflicts':starts-len(survivors),'full_survivors':sum(s['full_conflict_index']==0 for s in survivors),'vector_sha256':hashlib.sha256(vector.tobytes()).hexdigest()}
                summary.append({k:record[k] for k in ('mode','h','panel','candidate_starts','prefix_conflicts','full_survivors','vector_sha256')});cases.append(record)
                if keep_vectors:vectors.append(vector.tobytes())
    return cases,vectors,summary
def main():
    start=time.monotonic();receipt=json.loads((P/'source_receipt.json').read_text());assert receipt['sha256']==sha(P/'raw_collection.txt');text=(P/'raw_collection.txt').read_text(encoding='utf-8-sig');assert 'K. E. Holm, Helsinki, 1876.' in text and 'Lumikki' in text
    lo=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',text,re.M);hi=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',text,re.M);assert lo and hi and lo.end()<hi.start();body=text[lo.end():hi.start()];texts={'fi_letters':normalize(body,False),'fi_space':normalize(body,True)}
    for mode,source in texts.items():(P/(mode+'.normalized.txt')).write_text(source,encoding='utf8')
    assert sha(ROOT/'data/corpus.json')=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';corpus=json.loads((ROOT/'data/corpus.json').read_text())['full'];pf=preflight(list(map(len,corpus.values())));(P/'preflight.json').write_text(json.dumps(pf,separators=(',',':'))+'\n');print('PREFLIGHT_PASS',pf['physical_fixtures'],flush=True)
    cases,vectors,summary=scan(corpus,texts,True)
    with gzip.open(P/'certificate_vectors.bin.gz','wb') as f:f.write(b''.join(vectors))
    offset=0
    for case,vector in zip(cases,vectors):case['vector_offset']=offset;case['vector_length']=len(vector);offset+=len(vector)
    controls=[]
    for i in range(16):
        rename=list(range(83));random.Random(146100+i).shuffle(rename);raw={name:[rename[c] for c in row] for name,row in corpus.items()};cc,_,ss=scan(raw,texts,False);assert ss==summary and all(a['ranks']==b['ranks'] and a['prefix_survivors']==b['prefix_survivors'] for a,b in zip(cc,cases));controls.append({'index':i,'rename':rename,'raw_sha256':digest(raw),'summary_sha256':digest(ss),'all_ranks_and_survivors_identical':True});print('control',i,'invariant',flush=True)
    report={'status':'COMPLETE_SOURCE_WINDOW_NECESSARY_RANK_TEST','cases':cases,'controls':controls,'normalizations':{mode:{'characters':len(s),'sha256':hashlib.sha256(s.encode()).hexdigest()} for mode,s in texts.items()},'candidate_windows':sum(c['candidate_starts'] for c in cases),'prefix_surviving_windows':sum(len(c['prefix_survivors']) for c in cases),'full_surviving_windows':sum(c['full_survivors'] for c in cases),'vector_bytes':offset,'seconds':time.monotonic()-start,'source_receipt_sha256':sha(P/'source_receipt.json'),'raw_source_sha256':sha(P/'raw_collection.txt'),'preflight_sha256':sha(P/'preflight.json'),'vectors_sha256':sha(P/'certificate_vectors.bin.gz'),'producer_sha256':sha(__file__),'protocol_sha256':sha(P/'PROTOCOL.md'),'amendment_sha256':sha(P/'PRE_ACQUISITION_AMENDMENT.md'),'corpus_sha256':sha(ROOT/'data/corpus.json'),'actual_key':None,'actual_cells_loaded':1036,'source_is_hypothesis':True}
    (P/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n');print('FINISHED',report['candidate_windows'],report['prefix_surviving_windows'],report['full_surviving_windows'],flush=True)
if __name__=='__main__':main()
