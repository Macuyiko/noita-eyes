import csv,hashlib,html,io,itertools,json,re,unicodedata
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_text());cp=R/'data/corpus.json';source=R/r['source_path']
for field,path in [('corpus_sha256',cp),('source_sha256',source),('code_sha256',P/'run.py'),('plan_sha256',P/'PLAN.md')]:assert r[field]==sha(path.read_bytes())
assert r['source_sha256']=='85e79ba15f8ce99449206500a7cc94c63154d4de37d34b049a71cedaa7119a0a'
L=dict(zip(['E1','W1','E2','W2','E3','W3','E4','W4','E5'],[98,102,117,101,136,123,118,119,113]))
full=json.loads(cp.read_text())['full'];assert sum(map(len,full.values()))==1036
assert {n:len(row)-1 for n,row in full.items()}==L

def sig(rows):
    out={}
    for a,b in itertools.combinations(L,2):
        # Prefix length by first mismatching position, separately from runner.
        out[a+'/'+b]=next((i for i in range(min(len(rows[a]),len(rows[b]))) if rows[a][i]!=rows[b][i]),min(len(rows[a]),len(rows[b])))
    return out
assert r['target_signature']==sig({n:row[1:] for n,row in full.items()})

def hall(pool,positions,d,names,forbidden=()):
    domains=[{pool[key][start+d] for key,start in positions if len(pool[key])-start>=L[n] and pool[key][start+d] not in forbidden} for n in names]
    for mask in range(1,1<<len(names)):
        chosen=[domains[i] for i in range(len(names)) if mask>>i&1]
        if len(set.union(*chosen))<len(chosen):return False
    return True

def occurrences(pool,prefix):
    out=[]
    for key,text in sorted(pool.items()):
        offset=text.find(prefix)
        while offset!=-1:
            if len(text)-offset>=98:out.append((key,offset))
            offset=text.find(prefix,offset+1)
    return out

def verify_leaves(pool,item,d):
    prefix=item['prefix'];values=[]
    for n,(key,start) in item['leaves'].items():
        assert len(pool[key])-start>=L[n] and pool[key][start:start+d]==prefix[:d]
        values.append(pool[key][start+d])
    assert len(set(values))==len(values)

def check(pool,stored):
    inventories={d:defaultdict(list) for d in [24,20]}
    for key,text in sorted(pool.items()):
        for start in range(len(text)-97):
            for d in inventories:inventories[d][text[start:start+d]].append((key,start))
    assert stored['normalized_characters']==sum(map(len,pool.values()))
    assert stored['eligible_starts']==sum(max(0,len(s)-97) for s in pool.values())
    expected={}
    for d,names,field in [(24,['E1','W1','E2'],'p24'),(20,['E4','W4','E5'],'q20')]:
        expected[field]=sorted(prefix for prefix,positions in inventories[d].items() if hall(pool,positions,d,names))
        assert expected[field]==[item['prefix'] for item in stored[field]]
        for item in stored[field]:
            assert set(item['leaves'])==set(names);verify_leaves(pool,item,d)
    complete=[]
    for prefix in expected['q20']:
        e3=any(len(pool[key])-start>=L['E3'] and pool[key][start+9]!=prefix[9] for key,start in occurrences(pool,prefix[:9]))
        pair=hall(pool,occurrences(pool,prefix[:5]),5,['W2','W3'],[prefix[5]])
        if e3 and pair:complete.append(prefix)
    assert complete==[item['prefix'] for item in stored['q_complete']]
    possible=any(p[:2]==q[:2] and p[2]!=q[2] for p in expected['p24'] for q in complete)
    assert possible==(stored['witness'] is not None)
    if possible:
        chosen={n:pool[key][start:start+L[n]] for n,(key,start) in stored['witness'].items()}
        assert sig(chosen)==r['target_signature']
    return dict(p24=len(expected['p24']),q20=len(expected['q20']),q_complete=len(complete),full_tree=possible,
                max24_next_branches=max((len({pool[k][s+24] for k,s in positions}) for positions in inventories[24].values()),default=0))

reader=csv.reader(io.StringIO(source.read_text(encoding='utf-8-sig'),newline=''));header=next(reader);assert header.count('en')==1;en=header.index('en')
fields={}
for row in reader:
    if row and ('book' in row[0].lower() or 'tablet' in row[0].lower()):
        assert row[0] not in fields;fields[row[0]]=row[en]
assert len(fields)==63 and sorted(fields)==r['source_fields']
reports={}
for mode,record in r['sources'].items():
    pool={}
    for key,original in fields.items():
        text=html.unescape(unicodedata.normalize('NFC',original).lower())
        text=text.replace('\\n','\n').replace('\\r','\r').replace('\\t','\t')
        text=re.sub('<[^>]*>','',text)
        if mode=='letters':text=''.join(c for c in text if c in 'abcdefghijklmnopqrstuvwxyz')
        elif mode=='space':text=' '.join(re.sub('[^a-z]',' ',text).split())
        else:assert mode=='printable';text=' '.join(text.split())
        pool[key]=text
    assert sha(canonical(pool))==record['pool_sha256']
    reports[mode]=check(pool,record['search'])
c=r['calibration'];assert sha(canonical(c['rows']))==r['synthetic_input_sha256']
assert sig(c['rows'])==r['target_signature']
calibration=[check(c['rows'],c['positive']),check(c['damaged'],c['negative']),check({'one':'a'*1000},c['uniform']),check({str(i):c['rows']['E1'] for i in range(9)},c['duplicates'])]
assert calibration[0]['full_tree'] and all(not t['full_tree'] for t in calibration[1:])
assert calibration[0]['p24']==calibration[1]['p24']
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),dependencies={str(p):sha(p.read_bytes()) for p in [cp,source,P/'run.py',P/'PLAN.md']},sources=reports,calibrations=calibration,synthetic_input_sha256=r['synthetic_input_sha256'],key_hash='NOT_APPLICABLE: no cipher key fitted')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k not in ['dependencies','calibrations']}))
