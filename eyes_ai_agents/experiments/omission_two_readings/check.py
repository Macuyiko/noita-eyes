"""Audit each rejection witness directly; complete per-label sets for survivors."""
import gzip,hashlib,itertools,json,re,unicodedata
from collections import defaultdict
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent;R=P.parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
canonical=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
r=json.loads((P/'result.json').read_text())
for name,h in r['dependencies'].items():assert sha((R/name).read_bytes())==h
full=json.loads((R/'data/corpus.json').read_text())['full'];assert sum(map(len,full.values()))==1036

def classes(row):
    out=defaultdict(list)
    for i,c in enumerate(row[1:]):out[c].append(i)
    return [positions for positions in out.values() if len(positions)>=3]

def valid(row,text,start):return all(len({text[start+i] for i in positions})<=2 for positions in classes(row))

def check_record(row,text,record,vector=None):
    count=max(0,len(text)-(len(row)-1)+1);assert record['candidate_starts']==count and record['body_length']==len(row)-1
    constraints=record['constraints']
    for i,j,k in constraints:assert 0<=i<j<k<len(row)-1 and row[i+1]==row[j+1]==row[k+1]
    assert len({tuple(t) for t in constraints})==len(constraints)
    if vector is None:
        expected=[s for s in range(count) if valid(row,text,s)]
        assert expected==record['survivors']
    else:
        assert len(vector)==count and vector.dtype==np.dtype('<u2')
        assert np.all(vector<=len(constraints))
        survivors=np.flatnonzero(vector==0).tolist();assert survivors==record['survivors']
        values=np.fromiter(map(ord,text),dtype=np.uint32)
        # Do not rerun the producer's sequential filter or assume first-failure
        # ordering. Every supplied rejected-start witness is checked directly.
        for cid,(i,j,k) in enumerate(constraints,1):
            starts=np.flatnonzero(vector==cid)
            if not len(starts):continue
            a,b,c=values[starts+i],values[starts+j],values[starts+k]
            assert np.all(a!=b) and np.all(a!=c) and np.all(b!=c)
        assert all(valid(row,text,start) for start in survivors)
    assert record['rejected']==count-len(record['survivors'])
    return count,len(record['survivors'])

tiny=0
for raw in itertools.product(range(3),repeat=4):
    for text in itertools.product('abc',repeat=4):
        grouped=defaultdict(set)
        for c,ch in zip(raw,text):grouped[c].add(ch)
        direct=all(len(s)<=2 for s in grouped.values())
        triple=all(len({text[i],text[j],text[k]})<=2 for i,j,k in itertools.combinations(range(4),3) if raw[i]==raw[j]==raw[k])
        assert direct==triple;tiny+=1
assert tiny==r['tiny_predicates']==6561
physical=0
for order in itertools.permutations(range(3)):
    position={c:i for i,c in enumerate(order)}
    for rankmap in itertools.product('abc',repeat=3):
        for raw in itertools.product(range(3),repeat=5):
            if any(a==b for a,b in zip(raw,raw[1:])):continue
            decoded=[rankmap[position[raw[0]]]]
            for previous,current in zip(raw,raw[1:]):decoded.append(rankmap[position[current]-int(position[previous]<position[current])])
            # Include the full-order initial output as an extra endpoint check.
            assert all(len({ch for c,ch in zip(raw,decoded) if c==label})<=2 for label in range(3));physical+=1
assert physical==r['tiny_physical_traces']==7776

for plant in r['plants']:
    assert plant['size'] in [37,63] and sha(plant['source'].encode())==plant['source_sha256']
    key=plant['key'];assert sha(canonical(key))==plant['key_sha256'];order=key['order'];rankmap=key['rankmap'];assert sorted(order)==list(range(83)) and len(rankmap)==83
    position={c:i for i,c in enumerate(order)}
    assert {n:len(row) for n,row in plant['raw'].items()}=={n:len(row) for n,row in full.items()}
    for name,row in plant['raw'].items():
        assert all(a!=b for a,b in zip(row,row[1:]))
        decoded=''.join(rankmap[position[current]-int(position[previous]<position[current])] for previous,current in zip(row,row[1:]))
        start=plant['true_starts'][name];assert decoded==plant['source'][start:start+len(row)-1]
        check_record(row,plant['source'],plant['results'][name]);assert start in plant['results'][name]['survivors']
    negative=plant['negative'];check_record(plant['raw'][negative['panel']],negative['source'],negative['result']);assert negative['result']['survivors']==[]

source=(R/'experiments/lumikki_rank_source/raw_collection.txt').read_text(encoding='utf-8-sig')
lo=re.search(r'^\*\*\* START OF .*\*\*\*\s*$',source,re.M);hi=re.search(r'^\*\*\* END OF .*\*\*\*\s*$',source,re.M);assert lo and hi
body=unicodedata.normalize('NFC',source[lo.end():hi.start()]).lower();letters=set('abcdefghijklmnopqrstuvwxyzäöå');counts={};total=0
for mode,case in r['cases'].items():
    assert mode in ['fi_letters','fi_space']
    text=''.join(ch for ch in body if ch in letters) if mode=='fi_letters' else ' '.join(''.join(ch if ch in letters else ' ' for ch in body).split())
    assert len(text)==case['source_characters'] and text==(R/'experiments/lumikki_rank_source'/(mode+'.normalized.txt')).read_text(encoding='utf-8')
    assert set(case['panels'])==set(full);counts[mode]={}
    for name,record in case['panels'].items():
        blob=(P/record['certificate_file']).read_bytes();assert sha(blob)==record['certificate_sha256']
        vector=np.frombuffer(gzip.decompress(blob),dtype='<u2');number,survivors=check_record(full[name],text,record,vector);total+=number;counts[mode][name]=survivors
perm=r['renaming'];assert sorted(perm)==list(range(83))
for row in full.values():assert classes(row)==classes([perm[c] for c in row])
receipt=dict(status='PASS',checker_sha256=sha(Path(__file__).read_bytes()),result_sha256=sha((P/'result.json').read_bytes()),dependencies=r['dependencies'],candidate_windows=total,survivors=counts,tiny_predicates=tiny,tiny_physical_traces=physical,full_shaped_plants=2,scope='All rejected normalized-source body windows have a literal3readings contradiction. Only fixed restored-order omission with fixed rank map/source profiles excluded; no general mechanism/language exclusion.')
(P/'audit.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps({k:v for k,v in receipt.items() if k!='dependencies'}))
