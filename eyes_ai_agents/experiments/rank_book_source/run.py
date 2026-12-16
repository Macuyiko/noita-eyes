import csv
import hashlib
import html
import io
import itertools
import json
from pathlib import Path
import random
import re
import time
import unicodedata
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];MODES=['letters','space','printable']
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def save(p,x):
    with p.open('x',encoding='utf-8') as f:json.dump(x,f,indent=2)
def normalize(text,mode):
    text=html.unescape(unicodedata.normalize('NFC',text).lower())
    for escaped,actual in [(r'\n','\n'),(r'\r','\r'),(r'\t','\t')]:text=text.replace(escaped,actual)
    text=re.sub(r'<[^>]*>','',text)
    if mode=='letters':return ''.join(c for c in text if 'a'<=c<='z')
    if mode=='space':return ' '.join(''.join(c if 'a'<=c<='z' else ' ' for c in text).split())
    assert mode=='printable';return ' '.join(text.split())
def fields():
    path=ROOT/'experiments/book_source/resources/common.csv';b=path.read_bytes();assert sha(path)=='85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a';assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()=='538ab36fc2304fd1f9040406acff17c40f30b062';rows=csv.reader(io.StringIO(b.decode('utf-8-sig'),newline=''));header=next(rows);assert header.count('en')==1;column=header.index('en');out={}
    for row in rows:
        if row and ('book' in row[0].lower() or 'tablet' in row[0].lower()):assert row[0] not in out;out[row[0]]=row[column]
    assert len(out)==63;return out
def trace(row,h):
    last={};out=[None]*len(row)
    for i in range(h,len(row)):
        c=row[i]
        if c in last:out[i]=len(set(row[last[c]+1:i]))
        last[c]=i
    return out
def conflict(ranks,text,h,end):
    mapping={};positions={}
    for i in range(h,end):
        r=ranks[i]
        if r is None:continue
        char=text[i-h]
        if r in mapping and mapping[r]!=char:return None,dict(rank=r,full_positions=[positions[r],i],source_positions=[positions[r]-h,i-h],characters=[mapping[r],char])
        mapping[r]=char;positions.setdefault(r,i)
    return [[r,mapping[r]] for r in sorted(mapping)],None
def candidate(row,text,h):
    if len(text)!=len(row)-h:return dict(status='LENGTH',expected=len(row)-h,actual=len(text))
    ranks=trace(row,h);cut=2*len(row)//3;mapping,bad=conflict(ranks,text,h,cut)
    if bad:return dict(status='PREFIX_REPEAT_RANK_CONFLICT',certificate=bad)
    key=dict(mapping);forecast=[];counts={'MATCH':0,'WRONG':0,'UNKNOWN':0}
    for i in range(cut,len(row)):
        predicted=key.get(ranks[i]);actual=text[i-h];status='UNKNOWN' if predicted is None else 'MATCH' if predicted==actual else 'WRONG';counts[status]+=1;forecast.append(dict(full_position=i,source_position=i-h,rank=ranks[i],predicted=predicted,actual=actual,status=status))
    fullmap,fullbad=conflict(ranks,text,h,len(row));return dict(status='FULL_REPEAT_RANK_CONFLICT' if fullbad else 'SURVIVING_REPEAT_RELAXATION',prefix_map=mapping,prefix_map_sha256=digest(mapping),frozen_suffix=forecast,suffix_counts=counts,full_certificate=fullbad,full_map=fullmap,initial_key_recovered=False)
def analyze(rows,pool):
    records=[]
    for mode in MODES:
        for h in [0,1]:
            for name,row in zip(NAMES,rows):
                for key in sorted(pool):
                    text=normalize(pool[key],mode);records.append(dict(mode=mode,header_policy=h,panel=name,source_key=key,normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),result=candidate(row,text,h)))
    assert len(records)==3402;return records
def preflight(lengths,headers):
    tiny=0
    for n in range(2,6):
        for initial in itertools.permutations(range(n)):
            for word in itertools.product(range(n),repeat=4):
                front=list(initial);back=list(initial[::-1]);ranks=trace(word,0)
                for i,c in enumerate(word):
                    p=front.index(c);q=back.index(c);assert q==n-1-p
                    if ranks[i] is not None:assert ranks[i]==p and q==n-1-ranks[i]
                    front.pop(p);front.insert(0,c);back.pop(q);back.append(c)
                tiny+=1
    plants=[];forecast_counts={'MATCH':0,'WRONG':0,'UNKNOWN':0}
    for h in [0,1]:
        for i in range(8):
            s=11220261103+h*100+i;rng=random.Random(s);initial=list(range(83));rng.shuffle(initial);key=[chr(97+rng.randrange(6)) for _ in range(83)];rows=[];words=[];selected=[]
            for n,header in zip(lengths,headers):
                d=list(initial);row=[];text='';slots=[]
                for _ in range(n-h):p=rng.randrange(83);card=d.pop(p);d.insert(0,card);row.append(card);text+=key[p];slots.append(p)
                rows.append(([header] if h else [])+row);words.append(text);selected.append(slots)
            checks=[]
            for mode in MODES:
                per=[]
                for row,text in zip(rows,words):
                    text=normalize(text,mode);r=candidate(row,text,h);assert r['status']=='SURVIVING_REPEAT_RELAXATION' and r['suffix_counts']['WRONG']==0;per.append(r)
                    for k in forecast_counts:forecast_counts[k]+=r['suffix_counts'][k]
                checks.append(dict(mode=mode,results=per))
            # Damage a genuine equal-rank source pair, not a fabricated validator.
            witness=None
            for ri,row in enumerate(rows):
                ranks=trace(row,h);seen={}
                for j in range(h,2*len(row)//3):
                    if ranks[j] is None:continue
                    if ranks[j] in seen:witness=(ri,seen[ranks[j]],j);break
                    seen[ranks[j]]=j
                if witness:break
            assert witness;ri,first,last=witness;bad=list(words[ri]);bad[last-h]='z' if bad[last-h]!='z' else 'y';r=candidate(rows[ri],''.join(bad),h);assert r['status']=='PREFIX_REPEAT_RANK_CONFLICT';plants.append(dict(header_policy=h,index=i,seed=s,initial=initial,rank_map=key,key_sha256=digest(dict(initial=initial,rank_map=key,header_policy=h)),rows=rows,texts=words,selected_ranks=selected,checks=checks,negative=dict(panel=ri,full_positions=[first,last],mutated_text_sha256=hashlib.sha256(''.join(bad).encode()).hexdigest(),result=r)))
    return dict(tiny_trace_cases=tiny,plants=plants,forecast_counts=forecast_counts)
def main():
    started=time.monotonic();OUT.mkdir();corpus=ROOT/'data/corpus.json';assert sha(corpus)=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';raw=[read(corpus)['full'][n] for n in NAMES];assert sum(map(len,raw))==1036;pool=fields();pre=preflight([len(r) for r in raw],[r[0] for r in raw]);actual=analyze(raw,pool);n98path=ROOT/'experiments/factoradic_walk/results/report.json';controls=[]
    for c in read(n98path)['controls']:
        r=analyze(c['rows'],pool);assert r==actual;controls.append(dict(index=c['index'],rows_sha256=digest(c['rows']),records_sha256=digest(r),same_as_actual=True,statistical_separation=False))
    assert time.monotonic()-started<120;report=dict(experiment='N112',corpus_sha256=sha(corpus),source_sha256=sha(ROOT/'experiments/book_source/resources/common.csv'),source_receipt_sha256=sha(ROOT/'experiments/book_source/resources/receipt.json'),N98_report_sha256=sha(n98path),hashes={f:sha(HERE/f) for f in ['PROTOCOL.md','run.py']},field_count=len(pool),actual=actual,controls=controls,preflight=pre,elapsed_seconds=time.monotonic()-started,seed_order_language_fits=0,solution_claim=False)
    save(OUT/'report.json',report);matches=[r for r in actual if r['result']['status']!='LENGTH'];print('N112',len(actual),'sourcepairs/stream;lengthmatches',[(r['mode'],r['header_policy'],r['panel'],r['source_key'],r['result']['status']) for r in matches],flush=True);print('tiny',pre['tiny_trace_cases'],'forecast',pre['forecast_counts'],'seconds',report['elapsed_seconds'])
if __name__=='__main__':main()
