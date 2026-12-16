import gzip,hashlib,json,re,unicodedata
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_text(encoding='utf-8'))
for name,h in r['dependencies'].items():assert sha((R/name).read_bytes())==h
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036
receipt=json.loads((P/'source_receipt.json').read_text());raw=(P/'raw_2591.txt').read_bytes()
assert receipt['requested_url']=='https://www.gutenberg.org/ebooks/2591.txt.utf-8' and receipt['status']==200
assert receipt['sha256']==sha(raw) and receipt['bytes']==len(raw)<=1_500_000
source=(P/'raw_2591.txt').read_text(encoding='utf-8-sig');lo=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',source,re.M);hi=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',source,re.M);assert lo and hi
body=unicodedata.normalize('NFC',source[lo.end():hi.start()]).lower()
profiles=dict(en_letters=re.sub('[^a-z]','',body),en_space=' '.join(re.sub('[^a-z]',' ',body).split()),en_text=' '.join(body.split()))
for mode,text in profiles.items():
    rec=r['normalized'][mode];assert rec['characters']==len(text) and rec['sha256']==sha(text.encode())
    assert (P/rec['path']).read_text(encoding='utf-8')==text

def ranks(row):
    last={};out=[];body=row[1:]
    for i,c in enumerate(body):
        out.append(len(set(body[last[c]+1:i])) if c in last else None);last[c]=i
    return out

def validate_constraints(model,row,record):
    body=row[1:];known=ranks(row)
    for item in record['constraints']:
        if model=='endpoint_rank':
            value,i,j=item;assert 0<=i<j<len(body) and known[i]==known[j]==value
        else:
            i,j,k=item;assert 0<=i<j<k<len(body) and body[i]==body[j]==body[k]

def valid(model,row,text,start):
    if model=='endpoint_rank':
        values={}
        for i,rank in enumerate(ranks(row)):
            if rank is None:continue
            if rank in values and values[rank]!=text[start+i]:return False
            values[rank]=text[start+i]
    else:
        values={}
        for i,c in enumerate(row[1:]):
            values.setdefault(c,set()).add(text[start+i])
            if len(values[c])>2:return False
    return True

assert len(r['fixtures'])==6
for fixture in r['fixtures']:
    assert fixture['status']=='PASS_SUPPLIED_KEY';mode=fixture['profile'];model=fixture['model'];text=profiles[mode]
    assert sha(text.encode())==fixture['source_sha256'] and sha(canonical(fixture['key']))==fixture['key_sha256']
    order=fixture['key']['order'];rankmap=fixture['key']['rankmap'];assert sorted(order)==list(range(83)) and len(rankmap)==83
    assert {n:len(row) for n,row in fixture['raw'].items()}=={n:len(row) for n,row in full.items()}
    for name,row in fixture['raw'].items():
        decoded=[];deck=list(order);positions={c:i for i,c in enumerate(order)}
        for i,c in enumerate(row[1:]):
            if model=='endpoint_rank':
                rank=deck.index(c);decoded.append(rankmap[rank]);deck=[c]+[x for x in deck if x!=c]
            else:
                rank=positions[c]-int(positions[row[i]]<positions[c]);decoded.append(rankmap[rank])
        start=fixture['starts'][name];payload=text[start:start+len(row)-1]
        assert ''.join(decoded)==payload==fixture['payloads'][name]
        record=fixture['records'][name];validate_constraints(model,row,record)
        assert record['candidate_starts']==len(text)-len(row)+2 and start in record['survivors']
        assert all(valid(model,row,text,s) for s in record['survivors'])

summary={};total=0
assert set(r['actual'])==set(profiles)
for mode,models in r['actual'].items():
    text=profiles[mode];values=np.fromiter(map(ord,text),dtype=np.uint32);summary[mode]={}
    assert set(models)=={'endpoint_rank','previous_omission'}
    for model,records in models.items():
        summary[mode][model]=dict(windows=0,survivors=0);assert set(records)==set(full)
        for name,record in records.items():
            row=full[name];count=len(text)-len(row)+2;assert record['candidate_starts']==count and record['body_length']==len(row)-1
            validate_constraints(model,row,record)
            blob=(P/record['certificate_file']).read_bytes();assert sha(blob)==record['certificate_sha256']
            proof=np.frombuffer(gzip.decompress(blob),dtype='<u2');assert len(proof)==count and np.all(proof<=len(record['constraints']))
            survivors=np.flatnonzero(proof==0).tolist();assert survivors==record['survivors'] and all(valid(model,row,text,s) for s in survivors)
            for cid,item in enumerate(record['constraints'],1):
                starts=np.flatnonzero(proof==cid)
                if model=='endpoint_rank':
                    value,i,j=item;assert np.all(values[starts+i]!=values[starts+j])
                else:
                    i,j,k=item;a,b,c=values[starts+i],values[starts+j],values[starts+k]
                    assert np.all(a!=b) and np.all(a!=c) and np.all(b!=c)
            assert record['rejected']==count-len(survivors)
            summary[mode][model]['windows']+=count;summary[mode][model]['survivors']+=len(survivors);total+=count
out=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),dependencies=r['dependencies'],raw_source_sha256=sha(raw),source_profiles=r['normalized'],supplied_key_controls=6,true_payload_starts_retained=54,actual_scans=54,candidate_windows=total,outcomes=summary,scope='One fixed English collection/threeprofiles/two necessary source conditions only; not English/Grimm/general mechanism exclusion or actual plaintext/key recovery')
(P/'audit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ['dependencies','source_profiles']}))
