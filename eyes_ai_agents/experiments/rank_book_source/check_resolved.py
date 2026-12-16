"""Independent grouped-rank source certificates and physical mechanics audit."""
import copy
import csv
import hashlib
import html
import io
import itertools
import json
from pathlib import Path
import random
import re
import unicodedata
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];OUT=HERE/'results';NAMES=['E1','W1','E2','W2','E3','W3','E4','W4','E5'];MODES=['letters','space','printable']
def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def normalize(text,mode):
    value=html.unescape(unicodedata.normalize('NFC',text).lower()).replace('\\n','\n').replace('\\r','\r').replace('\\t','\t');value=re.sub('<[^>]*>','',value)
    if mode=='letters':return ''.join(c for c in value if c in 'abcdefghijklmnopqrstuvwxyz')
    if mode=='space':return ' '.join(''.join(c if c in 'abcdefghijklmnopqrstuvwxyz' else ' ' for c in value).split())
    assert mode=='printable';return ' '.join(value.split())
def ranks(row,h):
    last={};out=[None]*len(row)
    for i in range(h,len(row)):
        c=row[i]
        if c in last:out[i]=sum(when>last[c] for when in last.values())
        last[c]=i
    return out
def grouped(row,text,h,end):
    rr=ranks(row,h);groups={}
    for i in range(h,end):
        if rr[i] is not None:groups.setdefault(rr[i],[]).append(i)
    bad=[]
    for r,positions in groups.items():
        a=positions[0]
        for b in positions[1:]:
            if text[a-h]!=text[b-h]:bad.append((b,a,r));break
    if bad:
        b,a,r=min(bad);return None,dict(rank=r,full_positions=[a,b],source_positions=[a-h,b-h],characters=[text[a-h],text[b-h]])
    return [[r,text[groups[r][0]-h]] for r in sorted(groups)],None
def result(row,text,h):
    if len(text)!=len(row)-h:return dict(status='LENGTH',expected=len(row)-h,actual=len(text))
    prefix,bad=grouped(row,text,h,2*len(row)//3)
    if bad:return dict(status='PREFIX_REPEAT_RANK_CONFLICT',certificate=bad)
    mapping=dict(prefix);rr=ranks(row,h);forecast=[];counts={'MATCH':0,'WRONG':0,'UNKNOWN':0}
    for i in range(2*len(row)//3,len(row)):
        predicted=mapping.get(rr[i]);actual=text[i-h];status='UNKNOWN' if predicted is None else 'MATCH' if predicted==actual else 'WRONG';counts[status]+=1;forecast.append(dict(full_position=i,source_position=i-h,rank=rr[i],predicted=predicted,actual=actual,status=status))
    full,bad=grouped(row,text,h,len(row));return dict(status='FULL_REPEAT_RANK_CONFLICT' if bad else 'SURVIVING_REPEAT_RELAXATION',prefix_map=prefix,prefix_map_sha256=digest(prefix),frozen_suffix=forecast,suffix_counts=counts,full_certificate=bad,full_map=full,initial_key_recovered=False)
def certificate(row,text,h,c):
    rr=ranks(row,h);a,b=c['full_positions'];assert h<=a<b<len(row) and c['source_positions']==[a-h,b-h] and rr[a] is not None and rr[a]==rr[b]==c['rank'] and c['characters']==[text[a-h],text[b-h]] and text[a-h]!=text[b-h]
def reject(fn):
    try:fn()
    except (AssertionError,IndexError,KeyError,ValueError):return
    raise AssertionError('Damaged artifact accepted')
def main():
    report=read(OUT/'report.json')
    for f,h in report['hashes'].items():assert sha(HERE/f)==h
    corpus=ROOT/'data/corpus.json';assert sha(corpus)==report['corpus_sha256']=='6daf33645d33ccf0ebd2bbff2c66c8bd6df002ea8bcc5b9e60f94265ff337276';raw=[read(corpus)['full'][n] for n in NAMES];assert sum(map(len,raw))==1036;source=ROOT/'experiments/book_source/resources/common.csv';assert sha(source)==report['source_sha256']=='85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a';content=source.read_bytes();assert hashlib.sha1(b'blob '+str(len(content)).encode()+b'\0'+content).hexdigest()=='538ab36fc2304fd1f9040406acff17c40f30b062';assert sha(ROOT/'experiments/book_source/resources/receipt.json')==report['source_receipt_sha256'];stream=io.StringIO(content.decode('utf-8-sig'),newline='');header=next(csv.reader(stream));assert header.count('en')==1;english=header.index('en');reader=csv.DictReader(stream,fieldnames=[f'column_{i}' for i in range(len(header))]);pool={}
    for row in reader:
        key=row['column_0']
        if re.search('book|tablet',key,re.I):assert key not in pool;pool[key]=row[f'column_{english}']
    assert len(pool)==report['field_count']==63;expected=[];matches=[]
    for mode in MODES:
        for h in [0,1]:
            for name,row in zip(NAMES,raw):
                for key in sorted(pool):
                    text=normalize(pool[key],mode);r=result(row,text,h);record=dict(mode=mode,header_policy=h,panel=name,source_key=key,normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),result=r);expected.append(record)
                    if r['status']!='LENGTH':
                        matches.append(record)
                        if r['status']=='PREFIX_REPEAT_RANK_CONFLICT':certificate(row,text,h,r['certificate'])
                        elif r['full_certificate']:certificate(row,text,h,r['full_certificate'])
    assert expected==report['actual'] and len(expected)==3402 and len(matches)==4
    n98path=ROOT/'experiments/factoradic_walk/results/report.json';assert sha(n98path)==report['N98_report_sha256'];controls=read(n98path)['controls'];assert len(controls)==len(report['controls'])==16
    for control,record in zip(controls,report['controls']):
        assert sorted(control['mapping'])==list(range(83)) and control['rows']==[[control['mapping'][v] for v in row] for row in raw] and record['rows_sha256']==digest(control['rows']) and record['index']==control['index'] and record['same_as_actual'] and not record['statistical_separation'];counter=[]
        for mode in MODES:
            for h in [0,1]:
                for name,row,other in zip(NAMES,raw,control['rows']):
                    assert ranks(row,h)==ranks(other,h)
                    for key in sorted(pool):
                        text=normalize(pool[key],mode);counter.append(dict(mode=mode,header_policy=h,panel=name,source_key=key,normalized_sha256=hashlib.sha256(text.encode()).hexdigest(),result=result(other,text,h)))
        assert counter==expected and digest(counter)==record['records_sha256']
    tiny=0
    for n in range(2,6):
        for initial in itertools.permutations(range(n)):
            for word in itertools.product(range(n),repeat=4):
                rr=ranks(word,0);a=list(initial);b=list(initial[::-1])
                for i,c in enumerate(word):
                    left=a.index(c);right=b.index(c);assert right==n-1-left
                    if rr[i] is not None:assert left==rr[i]
                    a.remove(c);a=[c]+a;b.remove(c);b.append(c)
                tiny+=1
    assert tiny==report['preflight']['tiny_trace_cases']==81662;forecasts={'MATCH':0,'WRONG':0,'UNKNOWN':0};plantcells=0
    for plant in report['preflight']['plants']:
        h=plant['header_policy'];i=plant['index'];rng=random.Random(11220261103+h*100+i);initial=list(range(83));rng.shuffle(initial);key=[chr(97+rng.randrange(6)) for _ in range(83)];rows=[];texts=[];slots=[]
        for n,header in zip(map(len,raw),[r[0] for r in raw]):
            d=list(initial);row=[];text='';ps=[]
            for _ in range(n-h):p=rng.randrange(83);c=d.pop(p);d=[c]+d;row.append(c);text+=key[p];ps.append(p);plantcells+=1
            rows.append(([header] if h else [])+row);texts.append(text);slots.append(ps)
        assert plant['initial']==initial and plant['rank_map']==key and plant['rows']==rows and plant['texts']==texts and plant['selected_ranks']==slots and plant['key_sha256']==digest(dict(initial=initial,rank_map=key,header_policy=h))
        for mode,checked in zip(MODES,plant['checks']):
            assert checked['mode']==mode
            for row,text,saved in zip(rows,texts,checked['results']):
                text=normalize(text,mode);actual=result(row,text,h);assert actual==saved and actual['status']=='SURVIVING_REPEAT_RELAXATION' and actual['suffix_counts']['WRONG']==0
                for k in forecasts:forecasts[k]+=actual['suffix_counts'][k]
        neg=plant['negative'];ri=neg['panel'];a,b=neg['full_positions'];mutated=list(texts[ri]);mutated[b-h]='z' if mutated[b-h]!='z' else 'y';mutated=''.join(mutated);assert hashlib.sha256(mutated.encode()).hexdigest()==neg['mutated_text_sha256'];actual=result(rows[ri],mutated,h);assert actual==neg['result'] and actual['status']=='PREFIX_REPEAT_RANK_CONFLICT';certificate(rows[ri],mutated,h,actual['certificate'])
    assert len(report['preflight']['plants'])==16 and forecasts==report['preflight']['forecast_counts'] and forecasts==dict(MATCH=3840,WRONG=0,UNKNOWN=12864)
    record=matches[0];row=raw[NAMES.index(record['panel'])];text=normalize(pool[record['source_key']],record['mode']);h=record['header_policy'];c=record['result']['certificate'];bad=copy.deepcopy(c);bad['rank']+=1;reject(lambda:certificate(row,text,h,bad));bad=copy.deepcopy(c);bad['source_positions'][0]+=1;reject(lambda:certificate(row,text,h,bad));p=report['preflight']['plants'][0];saved=copy.deepcopy(p['checks'][0]['results'][0]);saved['prefix_map'][0][1]='z'
    def badmap():assert saved==result(p['rows'][0],p['texts'][0],p['header_policy'])
    reject(badmap);assert report['seed_order_language_fits']==0 and not report['solution_claim'];audit=dict(status='PASS',checker_sha256=sha(__file__),report_sha256=sha(OUT/'report.json'),actual_source_pairs=3402,total_pairs_including_controls=57834,length_compatible=4,all_four_prefix_conflicts=[dict(mode=r['mode'],h=r['header_policy'],panel=r['panel'],source=r['source_key'],certificate=r['result']['certificate']) for r in matches],tiny_physical_trace_cases=tiny,mechanical_plants=16,plant_cipher_cells=plantcells,frozen_forecasts=forecasts,damaged_artifacts_rejected=3,
        limitation='Exact whole selected-field/normalizer/header/rank-cipher alignment exclusions only; no source snippets, historical language/key or cipher-family exclusion. Renaming controls invariant, no statistical separation.')
    with (OUT/'audit.json').open('x',encoding='utf-8') as f:json.dump(audit,f,indent=2)
    print(json.dumps(audit))
if __name__=='__main__':main()
